"""Convert Blender PNG renders into optimized WebP images in public/research/."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
OUT = os.path.join(ROOT, "public", "research")
os.makedirs(OUT, exist_ok=True)

for fname in sorted(os.listdir(RENDERS)):
    if not fname.endswith(".png"):
        continue
    src = os.path.join(RENDERS, fname)
    stem = os.path.splitext(fname)[0]
    dst = os.path.join(OUT, f"{stem}.webp")
    with Image.open(src) as im:
        im.save(dst, "WEBP", quality=86, method=6)
    size_kb = os.path.getsize(dst) / 1024.0
    print(f"{dst}: {size_kb:.1f} KiB")
