"""Story-book kit: one printable black-and-white A4 PDF per course module.

Student's request (2026-12-07): teach each module "entirely without eliminating a single thing",
every concept as a vehicle ("closing and opening a window is a function"), mostly images and
flow charts, few words, a story told like a novel, printed in black and white.

A module script (notes/book/<m>/book.py) imports this kit, builds pages, calls render().
Code boxes come from <m>/code/<name>.rs and output boxes from <name>.out, written by
tools/book_run.py: the book never shows output that the machine did not print.
"""
from __future__ import annotations

import html
import pathlib
import subprocess

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
E = html.escape

CSS = """
@page { size: A4; margin: 13mm 14mm 15mm 14mm; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 11.5pt; color: #000; line-height: 1.38; margin: 0; }
.cover { height: 265mm; display: flex; flex-direction: column; justify-content: center; text-align: center; break-after: page; }
.cover h1 { font-size: 34pt; margin: 0 0 4mm 0; letter-spacing: 1px; }
.cover h2 { font-size: 15pt; font-weight: normal; font-style: italic; margin: 0 0 10mm 0; }
.chap { break-before: page; }
.chap .num { font-size: 11pt; letter-spacing: 3px; text-transform: uppercase; border-bottom: 2px solid #000; padding-bottom: 1mm; }
.chap h1 { font-size: 24pt; margin: 2mm 0 1mm 0; }
.chap .video { font-size: 10pt; font-style: italic; margin-bottom: 3mm; }
p { margin: 0 0 2.2mm 0; }
.story { font-size: 12pt; }
.story::first-letter { font-size: 26pt; float: left; line-height: 1; margin: 1mm 2mm 0 0; font-weight: bold; }
.scene { margin: 0 0 5mm 0; }
.scene h3, .lbl { break-after: avoid; }
.scene p { orphans: 3; widows: 3; }
.scene h3 { font-size: 13.5pt; margin: 3mm 0 1.5mm 0; border-left: 5px solid #000; padding-left: 2.5mm; font-family: Arial, sans-serif; }
.mentor { font-style: italic; border-left: 2px solid #000; padding: 0 0 0 3mm; margin: 2mm 0 3mm 2mm; }
.mentor b { font-style: normal; }
.wisdom { text-align: center; font-style: italic; font-size: 12.5pt; margin: 6mm 10mm; padding: 3mm 0; border-top: 1px solid #000; border-bottom: 1px solid #000; break-inside: avoid; }
svg { display: block; margin: 2mm auto; max-width: 100%; height: auto; break-inside: avoid; }
.code, .out { font-family: Consolas, 'Courier New', monospace; font-size: 8.9pt; line-height: 1.28; white-space: pre-wrap; margin: 1.5mm 0; padding: 2mm 3mm; break-inside: avoid; }
.code { border: 1.2px solid #000; background: #efefef; }
.out { border: 1.6px dashed #000; }
.lbl { font-family: Arial, sans-serif; font-size: 8pt; font-weight: bold; letter-spacing: 1px; margin-top: 2mm; }
table.t { border-collapse: collapse; width: 100%; font-size: 10pt; margin: 2mm 0; break-inside: avoid; }
table.t td, table.t th { border: 1px solid #000; padding: 1.2mm 2mm; vertical-align: top; }
table.t th { background: #e4e4e4; font-family: Arial, sans-serif; text-align: left; }
.road { border: 2.5px double #000; padding: 2mm 4mm; margin: 3mm 0; break-inside: avoid; }
.road b { font-family: Arial, sans-serif; }
.small { font-size: 9.5pt; }
"""


class Book:
    def __init__(self, title: str, code_dir: pathlib.Path):
        self.title, self.code_dir, self.parts = title, code_dir, []

    # ---- text blocks -------------------------------------------------------------------
    def raw(self, s: str):
        self.parts.append(s)

    def cover(self, title: str, sub: str, svg: str, foot: str = ""):
        self.raw(f'<div class="cover"><h1>{E(title)}</h1><h2>{E(sub)}</h2>{svg}<p class="small">{E(foot)}</p></div>')

    def chapter(self, num: str, title: str, video: str, story: str):
        self.raw(f'<div class="chap"><div class="num">{E(num)}</div><h1>{E(title)}</h1>'
                 f'<div class="video">{E(video)}</div><p class="story">{E(story)}</p></div>')

    def p(self, s: str):
        self.raw(f"<p>{s}</p>")

    def mentor(self, s: str, who: str = "The Old Mechanic"):
        self.raw(f'<div class="mentor"><b>{E(who)}:</b> {E(s)}</div>')

    def wisdom(self, s: str):
        self.raw(f'<div class="wisdom">{E(s)}</div>')

    def road(self, title: str, lines: list[str]):
        body = "<br>".join(lines)
        self.raw(f'<div class="road"><b>{E(title)}</b><br>{body}</div>')

    def table(self, head: list[str], rows: list[list[str]]):
        h = "".join(f"<th>{E(c)}</th>" for c in head)
        r = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
        self.raw(f'<table class="t"><tr>{h}</tr>{r}</table>')

    # ---- code and real output -------------------------------------------------------------
    def code_text(self, name: str, keep: tuple[int, int] | None = None) -> str:
        lines = (self.code_dir / f"{name}.rs").read_text(encoding="utf-8").rstrip("\n").splitlines()
        if keep:
            lines = lines[keep[0] - 1:keep[1]]
        return "\n".join(lines)

    def out_text(self, name: str) -> str:
        return (self.code_dir / f"{name}.out").read_text(encoding="utf-8").rstrip("\n")

    def scene(self, title: str, text: str = "", svg: str = "", code: str | None = None,
              out: str | None = None, keep: tuple[int, int] | None = None, after: str = "",
              out_label: str = "THE MACHINE SAYS (real run)", cmd: str = ""):
        s = [f'<div class="scene"><h3>{E(title)}</h3>']
        if text:
            s.append(f"<p>{text}</p>")
        if svg:
            s.append(svg)
        if cmd:
            s.append(f'<div class="lbl">TYPED IN THE TERMINAL</div><div class="code">{E(cmd)}</div>')
        if code:
            s.append(f'<div class="lbl">WRITTEN ({E(code)}.rs)</div><div class="code">{E(self.code_text(code, keep))}</div>')
        if out:
            s.append(f'<div class="lbl">{E(out_label)}</div><div class="out">{E(self.out_text(out))}</div>')
        if after:
            s.append(f"<p>{after}</p>")
        s.append("</div>")
        self.raw("".join(s))

    # ---- render ---------------------------------------------------------------------------
    def render(self, html_path: pathlib.Path, pdf_path: pathlib.Path, profile: pathlib.Path):
        doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{E(self.title)}</title>'
               f"<style>{CSS}</style></head><body>{''.join(self.parts)}</body></html>")
        html_path.write_text(doc, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={profile}",
                        "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
                       check=True, capture_output=True)


# ======== black-and-white SVG drawing kit =====================================================
def svg(w: int, h: int, *items: str, width: str = "100%") -> str:
    return (f'<svg viewBox="0 0 {w} {h}" width="{width}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Arial, sans-serif">'
            '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker>'
            '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1"/></pattern></defs>'
            + "".join(items) + "</svg>")


def text(x, y, s, size=14, anchor="middle", weight="normal", italic=False, mono=False, fill="#000"):
    fam = ' font-family="Consolas, monospace" xml:space="preserve"' if mono else ""
    st = ' font-style="italic"' if italic else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"{st}{fam} fill="{fill}">{E(s)}</text>'


def lines(x, y, rows, size=14, gap=None, anchor="middle", mono=False, weight="normal"):
    gap = gap or size + 4
    return "".join(text(x, y + i * gap, r, size, anchor, weight, mono=mono) for i, r in enumerate(rows))


def box(x, y, w, h, rows=(), size=14, dash=False, fill="#fff", r=8, sw=2, mono=False, bold_first=False, anchor="middle"):
    d = ' stroke-dasharray="7,5"' if dash else ""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="#000" stroke-width="{sw}"{d}/>'
    n = len(rows)
    gap = size + 5
    y0 = y + h / 2 - (n - 1) * gap / 2 + size * 0.35
    tx = x + w / 2 if anchor == "middle" else x + 10
    for i, row in enumerate(rows):
        s += text(tx, y0 + i * gap, row, size, anchor, "bold" if (bold_first and i == 0) else "normal", mono=mono)
    return s


def arrow(x1, y1, x2, y2, label="", dash=False, size=12, lx=None, ly=None, sw=2):
    d = ' stroke-dasharray="6,4"' if dash else ""
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{sw}" marker-end="url(#ar)"{d}/>'
    if label:
        s += text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2 - 6, label, size, italic=True)
    return s


def diamond(cx, cy, w, h, rows, size=13):
    s = f'<path d="M{cx},{cy-h/2} L{cx+w/2},{cy} L{cx},{cy+h/2} L{cx-w/2},{cy} Z" fill="#fff" stroke="#000" stroke-width="2"/>'
    return s + lines(cx, cy - (len(rows) - 1) * (size + 3) / 2 + size * 0.35, rows, size)


def cross(x, y, s=18):
    return (f'<line x1="{x-s}" y1="{y-s}" x2="{x+s}" y2="{y+s}" stroke="#000" stroke-width="4"/>'
            f'<line x1="{x-s}" y1="{y+s}" x2="{x+s}" y2="{y-s}" stroke="#000" stroke-width="4"/>')


def tick(x, y, s=14):
    return f'<path d="M{x-s},{y} L{x-s/3},{y+s*0.7} L{x+s},{y-s*0.8}" fill="none" stroke="#000" stroke-width="4"/>'


def _g(x, y, s, body, label, lw):
    lab = text(lw / 2, 82, label, 15, weight="bold") if label else ""
    return f'<g transform="translate({x},{y}) scale({s})">{body}{lab}</g>'


def _wheel(cx, cy, r=11):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#000"/><circle cx="{cx}" cy="{cy}" r="{r*0.38}" fill="#fff"/>'


def car(x, y, s=1.0, label="", fill="#fff"):
    b = (f'<path d="M0,52 L0,36 Q0,30 9,28 L32,25 L48,8 L98,8 L116,25 L132,29 Q140,31 140,40 L140,52 Z" fill="{fill}" stroke="#000" stroke-width="2.4"/>'
         '<path d="M52,13 L72,13 L72,25 L38,25 Z" fill="#ccc" stroke="#000" stroke-width="1.5"/>'
         '<path d="M77,13 L95,13 L109,25 L77,25 Z" fill="#ccc" stroke="#000" stroke-width="1.5"/>'
         + _wheel(32, 54) + _wheel(110, 54))
    return _g(x, y, s, b, label, 140)


def truck(x, y, s=1.0, label="", fill="#fff"):
    b = (f'<rect x="52" y="0" width="118" height="54" fill="{fill}" stroke="#000" stroke-width="2.4"/>'
         f'<path d="M0,54 L0,24 Q0,16 8,16 L34,16 L48,32 L48,54 Z" fill="{fill}" stroke="#000" stroke-width="2.4"/>'
         '<path d="M7,21 L31,21 L42,32 L7,32 Z" fill="#ccc" stroke="#000" stroke-width="1.5"/>'
         + _wheel(24, 56) + _wheel(110, 56) + _wheel(142, 56))
    return _g(x, y, s, b, label, 170)


def bus(x, y, s=1.0, label="", fill="#fff"):
    w = "".join(f'<rect x="{12+i*26}" y="9" width="20" height="16" fill="#ccc" stroke="#000" stroke-width="1.3"/>' for i in range(6))
    b = (f'<rect x="0" y="0" width="175" height="54" rx="7" fill="{fill}" stroke="#000" stroke-width="2.4"/>' + w
         + '<rect x="12" y="30" width="16" height="22" fill="none" stroke="#000" stroke-width="1.3"/>'
         + _wheel(36, 56) + _wheel(144, 56))
    return _g(x, y, s, b, label, 175)


def bike(x, y, s=1.0, label=""):
    b = ('<circle cx="20" cy="50" r="17" fill="none" stroke="#000" stroke-width="3"/>'
         '<circle cx="100" cy="50" r="17" fill="none" stroke="#000" stroke-width="3"/>'
         '<path d="M20,50 L50,50 L80,22 L100,50 M50,50 L40,22 M32,22 L50,22 M74,16 L88,16 L80,22" fill="none" stroke="#000" stroke-width="3"/>')
    return _g(x, y, s, b, label, 120)


def plane(x, y, s=1.0, label="", floats=False):
    b = ('<path d="M0,30 Q10,18 40,18 L130,18 Q150,22 150,30 Q150,38 130,40 L30,40 Q8,40 0,30 Z" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         '<path d="M60,22 L95,22 L80,0 L70,0 Z" fill="#ccc" stroke="#000" stroke-width="2"/>'
         '<path d="M125,18 L140,2 L150,2 L145,20" fill="#fff" stroke="#000" stroke-width="2"/>')
    if floats:
        b += ('<path d="M40,40 L40,52 M110,40 L110,52" stroke="#000" stroke-width="2"/>'
              '<rect x="25" y="52" width="100" height="9" rx="4" fill="#fff" stroke="#000" stroke-width="2"/>')
    else:
        b += _wheel(45, 50, 8) + _wheel(115, 50, 8)
    return _g(x, y, s, b, label, 150)


def waves(x, y, w, n=6):
    seg = w / n
    d = f"M{x},{y}" + "".join(f" q{seg/4},-7 {seg/2},0 t{seg/2},0" for _ in range(n))
    return f'<path d="{d}" fill="none" stroke="#000" stroke-width="2"/>'


def key(x, y, s=1.0, label=""):
    b = ('<circle cx="12" cy="12" r="10" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         '<path d="M22,12 L60,12 M50,12 L50,22 M58,12 L58,20" stroke="#000" stroke-width="2.4" fill="none"/>')
    lab = text(30, 42, label, 13, weight="bold") if label else ""
    return f'<g transform="translate({x},{y}) scale({s})">{b}{lab}</g>'


def gate(x, y, open_=True, label=""):
    bar = (f'<line x1="{x+12}" y1="{y+6}" x2="{x+40}" y2="{y-50}" stroke="#000" stroke-width="7"/>' if open_ else
           f'<line x1="{x+12}" y1="{y+6}" x2="{x+110}" y2="{y+6}" stroke="#000" stroke-width="7" stroke-dasharray="14,8"/>')
    s = f'<rect x="{x}" y="{y}" width="24" height="60" fill="url(#hatch)" stroke="#000" stroke-width="2"/>' + bar
    if label:
        s += text(x + 12, y + 80, label, 13, weight="bold")
    return s
