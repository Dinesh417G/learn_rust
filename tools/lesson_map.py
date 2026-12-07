"""One-page picture of a retold course video: tiles from a spec file -> HTML (render with Edge).
Usage: python tools/lesson_map.py notes/img/specs/<id>.py notes/img/<name>.html
Spec defines TITLE, SUB, TILES = [(title, colour, known, video_line, code_lines, result, result_colour)]."""
import runpy, sys
spec = runpy.run_path(sys.argv[1]); TITLE, SUB, tiles = spec["TITLE"], spec["SUB"], spec["TILES"]
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
W, TW, TH, G, TOP = 1200, 570, 300, 20, 90
ROWS = (len(tiles) + 1) // 2
out = [f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0;background:#fff;font-family:Segoe UI,Arial,sans-serif}}</style></head><body>',
       f'<svg width="{W}" height="{TOP + ROWS*(TH+G)}" xmlns="http://www.w3.org/2000/svg">',
       '<style>.h{font-size:30px;font-weight:700;fill:#222}.tt{font-size:21px;font-weight:700;fill:#fff}.v{font-size:16px;fill:#666;font-style:italic}.c{font-family:Consolas,monospace;font-size:17px;fill:#e8e8e8}.r{font-family:Consolas,monospace;font-size:16px;font-weight:700}.k{font-size:15px;font-weight:700;fill:#2e7d32}</style>',
       f'<text x="20" y="44" class="h">{esc(TITLE)}</text>',
       f'<text x="20" y="74" font-size="18" fill="#555">{esc(SUB)}</text>']
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
for i, (title, col, known, vid, code, res, rcol) in enumerate(tiles):
    x = G + (i % 2) * (TW + G); y = TOP + (i // 2) * (TH + G)
    out.append(f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="12" fill="#fafafa" stroke="{col}" stroke-width="3"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{TW}" height="44" rx="12" fill="{col}"/><rect x="{x}" y="{y+30}" width="{TW}" height="14" fill="{col}"/>')
    out.append(f'<text x="{x+16}" y="{y+30}" class="tt">{esc(title)}</text>')
    if known:
        out.append(f'<text x="{x+TW-16}" y="{y+30}" text-anchor="end" class="tt">&#10004; known</text>')
    out.append(f'<text x="{x+16}" y="{y+72}" class="v">{esc(vid)}</text>')
    out.append(f'<rect x="{x+14}" y="{y+86}" width="{TW-28}" height="{24*len(code)+20}" rx="8" fill="#272822"/>')
    for j, line in enumerate(code):
        out.append(f'<text x="{x+28}" y="{y+112+24*j}" class="c" xml:space="preserve">{esc(line)}</text>')
    out.append(f'<text x="{x+16}" y="{y+TH-22}" class="r" fill="{rcol}">{esc(res)}</text>')
out.append('</svg></body></html>')
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))
