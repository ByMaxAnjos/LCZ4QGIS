"""Build lcz4qgis/icons/lcz.svg: a reduced crop of the manual's cover mosaic.

The cell rules below are the ones in manual/build.py (cover mosaic); they are
deterministic, so the icon shows exactly the same cells as a window of the cover figure.

    python tools/build_icon.py [first_col] [size]      # default: 6 10
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lcz4qgis"))
LCZ_COLORS = ["#910613", "#D9081C", "#FF0A22", "#C54F1E", "#FF6628", "#FF985E", "#FDED3F", "#BBBBBB", "#FFCBAB",
              "#565656", "#006A18", "#00A926", "#628432", "#B5DA7F", "#000000", "#FCF7B1", "#656BFA"]


def cover_cell(r, c):
    """Palette index of cell (r, c) of the 10 x 26 cover mosaic (same rules as manual/build.py)."""
    nx, ny = (c - 10.5) / 13.0, (r - 4.5) / 5.5
    d = (nx * nx * 0.8 + ny * ny * 1.15) ** 0.5
    h = ((r * 73856093) ^ (c * 19349663) ^ ((r + 3) * (c + 7) * 83492791)) % 1000 / 1000.0
    if c >= 19 and r >= 7 and (c + r) >= 28:
        idx = 16
    elif c >= 20 and r <= 1:
        idx = 16
    elif d < 0.30 + (h - 0.5) * 0.10:
        idx = 0 if h > 0.55 else (1 if h > 0.28 else 4)
    elif d < 0.55 + (h - 0.5) * 0.20:
        idx = 4 if h < 0.30 else (5 if h < 0.55 else (1 if h < 0.72 else 8))
    elif d < 0.82 + (h - 0.5) * 0.30:
        idx = 9 if h < 0.22 else (13 if h < 0.50 else (12 if h < 0.76 else (11 if h < 0.92 else 14)))
    else:
        idx = 10 if h < 0.30 else (13 if h < 0.58 else (11 if h < 0.86 else (14 if h < 0.95 else 12)))
    return 12 if h > 0.975 else idx


def svg(first_col=6, size=10):
    pad, gap = 5.0, 1.0
    pitch = (64 - 2 * pad + gap) / size
    cell = pitch - gap
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">',
           '  <rect width="64" height="64" rx="13" fill="#ffffff"/>',
           '  <rect x="0.5" y="0.5" width="63" height="63" rx="12.5" fill="none" stroke="#d8dce0"/>']
    for r in range(size):
        for c in range(size):
            col = LCZ_COLORS[cover_cell(r * 10 // size, first_col + c)]
            out.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="1.3" fill="%s"/>'
                       % (pad + c * pitch, pad + r * pitch, cell, cell, col))
    return "\n".join(out + ["</svg>", ""])


if __name__ == "__main__":
    fc = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    dest = os.path.join(HERE, "..", "lcz4qgis", "icons", "lcz.svg")
    with open(dest, "w") as fh:
        fh.write(svg(fc, n))
    print("wrote", os.path.normpath(dest), "window cols", fc, "-", fc + n - 1, "size", n)
