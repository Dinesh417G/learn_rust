"""Capture one course video while it plays: speaker audio + screen, then a transcript.

Student's request (2026-12-07): "in project_explore start it, use claude model, play trait
video from start to finish, get the teaching he have done and the picture, reframe it in a
way that I can learn like the car example".

Runs with project_explore's venv (pyaudiowpatch WASAPI loopback + faster-whisper):
  D:/project_explore/.venv/Scripts/python.exe tools/lesson_capture.py record <outdir> <seconds> [noscreen]
  (quiet capture while the student uses the PC: in the lesson page's same-origin player
  iframe, Wistia.api.all()[0] -> .volume(0.06), .playbackRate(1.5), .time(0), .play();
  transcribe normalises the level)
  D:/project_explore/.venv/Scripts/python.exe tools/lesson_capture.py transcribe <outdir>
  D:/project_explore/.venv/Scripts/python.exe tools/lesson_capture.py slides <outdir>

Output stays in ardan/capture/ (gitignored): the course is paid material, the repo is public.
"""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

FFMPEG = "ffmpeg"


def record(outdir: Path, seconds: float, screen_on: bool = True) -> None:
    import pyaudiowpatch as pa

    outdir.mkdir(parents=True, exist_ok=True)
    p = pa.PyAudio()
    dev = p.get_default_wasapi_loopback()
    rate = int(dev["defaultSampleRate"])
    ch = int(dev["maxInputChannels"])
    wav = wave.open(str(outdir / "audio.wav"), "wb")
    wav.setnchannels(ch)
    wav.setsampwidth(2)
    wav.setframerate(rate)
    lock = threading.Lock()

    def cb(in_data, frame_count, time_info, status):
        with lock:
            wav.writeframes(in_data)
        return (None, pa.paContinue)

    screen = None if not screen_on else subprocess.Popen(
        [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "gdigrab", "-framerate", "1",
         "-i", "desktop", "-t", str(seconds), "-c:v", "libx264", "-preset", "ultrafast",
         "-crf", "20", "-pix_fmt", "yuv420p", str(outdir / "screen.mp4")],
        stdin=subprocess.PIPE,
    )
    stream = p.open(format=pa.paInt16, channels=ch, rate=rate, input=True,
                    input_device_index=dev["index"], frames_per_buffer=1024, stream_callback=cb)
    stream.start_stream()
    # keep-alive (2026-12-09): with no render stream open, this endpoint's loopback delivered 0 bytes even while
    # Chrome played (three silent first takes). A silent output stream on the same device keeps it delivering.
    out = p.get_device_info_by_index(p.get_host_api_info_by_type(pa.paWASAPI)["defaultOutputDevice"])
    och = int(out["maxOutputChannels"])
    keep = p.open(format=pa.paInt16, channels=och, rate=int(out["defaultSampleRate"]), output=True,
                  output_device_index=out["index"], frames_per_buffer=1024,
                  stream_callback=lambda d, n, t, st: (bytes(n * 2 * och), pa.paContinue))
    keep.start_stream()
    print(f"recording {seconds:.0f} s from {dev['name']} + screen", flush=True)
    t0 = time.time()
    while time.time() - t0 < seconds:
        time.sleep(0.5)
    stream.stop_stream()
    stream.close()
    keep.stop_stream()
    keep.close()
    with lock:
        wav.close()
    p.terminate()
    if screen:
        screen.wait(timeout=60)
    print("done", flush=True)


def transcribe(outdir: Path) -> None:
    from faster_whisper import WhisperModel

    root = os.path.join(os.environ["LOCALAPPDATA"], "ProjectExplore", "models")
    model = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=root)
    import numpy as np

    # project_explore's PyAV is too new for faster-whisper's file decoder: hand it samples.
    with wave.open(str(outdir / "audio.wav"), "rb") as w:
        ch, rate = w.getnchannels(), w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(axis=1)
    n = int(len(x) * 16000 / rate)
    x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    # Player runs at low volume and the coach's voice is loud: level each 0.5 s window to the
    # same RMS (gain capped at 40x, silence left alone), so a quiet video is not dropped by VAD.
    win = 8000
    for i in range(0, len(x), win):
        seg = x[i:i + win]
        rms = float(np.sqrt((seg ** 2).mean())) if len(seg) else 0.0
        if rms > 3e-4:
            x[i:i + win] = seg * min(0.08 / rms, 40.0)
    x = np.clip(x, -0.99, 0.99).astype(np.float32)
    segs, _ = model.transcribe(x, language="en", vad_filter=True)
    lines = []
    for s in segs:
        m, sec = divmod(int(s.start), 60)
        lines.append(f"[{m}:{sec:02d}] {s.text.strip()}")
    (outdir / "transcript.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines)} lines -> {outdir / 'transcript.txt'}")


def slides(outdir: Path) -> None:
    sd = outdir / "slides"
    sd.mkdir(exist_ok=True)
    for f in sd.glob("*.png"):
        f.unlink()
    subprocess.run(
        [FFMPEG, "-hide_banner", "-loglevel", "error", "-i", str(outdir / "screen.mp4"),
         "-vf", "select='gt(scene,0.08)'", "-fps_mode", "vfr", str(sd / "s%03d.png")],
        check=True,
    )
    print(f"{len(list(sd.glob('*.png')))} slides -> {sd}")


if __name__ == "__main__":
    cmd, out = sys.argv[1], Path(sys.argv[2])
    if cmd == "record":
        record(out, float(sys.argv[3]), screen_on="noscreen" not in sys.argv[4:])
    elif cmd == "transcribe":
        transcribe(out)
    elif cmd == "slides":
        slides(out)
    else:
        sys.exit(f"unknown command {cmd}")
