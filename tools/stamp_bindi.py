#!/usr/bin/env python3
"""Stamp a vermilion bindi between the brows, geometry read from the skel source.
The prompt token failed six ways, so the dot is drawn. Usage: stamp_bindi.py <render> <skel> <out>
"""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw

SRC = Path(__file__).with_name('drawskel.py'); DOT = 3.0; DYE = (198, 38, 24); BROW = 0.08

def head_box(c):
    m = re.search(rf"'{c}':dict$$.*?head=$$(\d+),(\d+),(\d+)$$", SRC.read_text(), re.S)
    if not m: sys.exit(f'no head tuple for {c} in {SRC}')
    return tuple(int(m.group(i)) for i in (1, 2, 3))

def main():
    if len(sys.argv) != 4: sys.exit('usage: stamp_bindi.py <render> <skel> <out>')
    render, skel, out = sys.argv[1:]
    cx, cy, r = head_box(Path(skel).stem.replace('skel-', ''))
    im = Image.open(render).convert('RGB')
    s = im.width / Image.open(skel).width
    x, y = cx * s, (cy + BROW * r) * s
    rad = max(1.0, DOT * s * r / 73.0)
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([x - rad, y - rad, x + rad, y + rad], fill=DYE + (232,))
    Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB').save(out)
    print(f'bindi {Path(out).name} {x:.0f},{y:.0f} r={rad:.1f}')

main()
