"""Drive a Rusty Engine game window for the book: start the exe, find its window, take screenshots, press keys and
click the mouse INSIDE that window only (every input checks first that the game window is the foreground window;
if it is not, the input is skipped and logged), capture stdout, stop the game.

Used by ws_run.py (Books 21-22). Windows only (ctypes user32 + PIL.ImageGrab).

Script steps (a list of tuples):
  ("wait", seconds)
  ("shot", "name")                 screenshot of the client area -> <out>/name.png
  ("hold", "right", seconds)       hold a key (names in VK below)
  ("tap", "q")                     press and release a key
  ("keydown", "up") / ("keyup", "up")   press / release a key (screenshots can be taken while it is held)
  ("click", x, y)                  left click at GAME coordinates (0,0 = centre, y up, logical pixels)
  ("move", x, y)                   move the cursor to game coordinates
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import threading
import time
from pathlib import Path

from PIL import ImageGrab

user32 = ctypes.WinDLL("user32", use_last_error=True)
user32.SetProcessDPIAware()

# virtual key, scan code, extended
VK = {
    "up": (0x26, 0x48, True), "down": (0x28, 0x50, True), "left": (0x25, 0x4B, True), "right": (0x27, 0x4D, True),
    "w": (0x57, 0x11, False), "a": (0x41, 0x1E, False), "s": (0x53, 0x1F, False), "d": (0x44, 0x20, False),
    "q": (0x51, 0x10, False), "r": (0x52, 0x13, False), "space": (0x20, 0x39, False), "c": (0x43, 0x2E, False),
    "esc": (0x1B, 0x01, False),
}

INPUT_KEYBOARD, INPUT_MOUSE = 1, 0
KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP = 0x1, 0x2
MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP = 0x2, 0x4


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD), ("time", wt.DWORD),
                ("dwExtraInfo", ctypes.c_size_t)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("pad", ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("u", _U)]


def _send(inp):
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def _key(name, up):
    vk, scan, ext = VK[name]
    flags = (KEYEVENTF_EXTENDEDKEY if ext else 0) | (KEYEVENTF_KEYUP if up else 0)
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.u.ki = KEYBDINPUT(vk, scan, flags, 0, 0)
    _send(inp)


def _mouse(flags):
    inp = INPUT(type=INPUT_MOUSE)
    inp.u.mi = MOUSEINPUT(0, 0, 0, flags, 0, 0)
    _send(inp)


def find_window(pid, timeout=30.0):
    """The visible top-level window of process pid (the game window), or None."""
    found = []
    proc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def cb(hwnd, _):
        p = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(hwnd):
            r = wt.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(r))
            if r.right > 200:
                found.append(hwnd)
        return True

    end = time.time() + timeout
    while time.time() < end:
        found.clear()
        user32.EnumWindows(proc(cb), 0)
        if found:
            return found[0]
        time.sleep(0.2)
    return None


def title(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(hwnd, buf, 256)
    return buf.value


def client_box(hwnd):
    r = wt.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    pt = wt.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    return pt.x, pt.y, pt.x + r.right, pt.y + r.bottom


def scale(hwnd):
    return user32.GetDpiForWindow(hwnd) / 96.0


def to_screen(hwnd, x, y):
    x0, y0, x1, y1 = client_box(hwnd)
    s = scale(hwnd)
    return int((x0 + x1) / 2 + x * s), int((y0 + y1) / 2 - y * s)


def play(exe, script, out: Path, env=None, cwd=None, run_after=3.0, log=None):
    """Run exe with the script. Returns dict(stdout lines, exit code, notes, window title, client size)."""
    out.mkdir(parents=True, exist_ok=True)
    notes = []
    p = subprocess.Popen([str(exe)], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", env=dict(os.environ, **(env or {})),
                         creationflags=0)
    lines = []
    t_start = time.time()

    def reader():
        for line in p.stdout:
            lines.append((time.time() - t_start, line.rstrip()))

    th = threading.Thread(target=reader, daemon=True)
    th.start()
    hwnd = find_window(p.pid)
    info = {"title": None, "size": None}
    if hwnd is None:
        notes.append("no window found")
    else:
        info["title"] = title(hwnd)
        x0, y0, x1, y1 = client_box(hwnd)
        info["size"] = (x1 - x0, y1 - y0, scale(hwnd))
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.5)

    def fg_ok():
        ok = hwnd is not None and user32.GetForegroundWindow() == hwnd
        if not ok:
            notes.append(f"{time.time() - t_start:.1f}s input skipped: game window not in front")
        return ok

    for step in script:
        if p.poll() is not None:
            notes.append(f"game ended before step {step}")
            break
        kind = step[0]
        if kind == "wait":
            time.sleep(step[1])
        elif kind == "shot" and hwnd:
            ImageGrab.grab(bbox=client_box(hwnd), all_screens=True).save(out / f"{step[1]}.png")
        elif kind == "hold" and fg_ok():
            _key(step[1], False)
            time.sleep(step[2])
            _key(step[1], True)
        elif kind in ("keydown", "keyup") and fg_ok():
            _key(step[1], kind == "keyup")
        elif kind == "tap" and fg_ok():
            _key(step[1], False)
            time.sleep(0.08)
            _key(step[1], True)
        elif kind in ("click", "move") and fg_ok():
            sx, sy = to_screen(hwnd, step[1], step[2])
            user32.SetCursorPos(sx, sy)
            time.sleep(0.12)
            if kind == "click":
                _mouse(MOUSEEVENTF_LEFTDOWN)
                time.sleep(0.06)
                _mouse(MOUSEEVENTF_LEFTUP)
                time.sleep(0.1)
    # let the game end by itself if the script asked it to quit, else stop it
    end = time.time() + run_after
    while time.time() < end and p.poll() is None:
        time.sleep(0.1)
    if p.poll() is None:
        p.kill()
        notes.append("stopped by the robot (game was still running)")
    p.wait()
    th.join(timeout=2)
    return {"lines": lines, "code": p.returncode, "notes": notes, "secs": time.time() - t_start, **info}
