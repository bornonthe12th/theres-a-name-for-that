"""Contact sheet of review stills: python -m tnft.tools.contact OUT.jpg a.png b.png ... (shows TikTok safe area)"""
import sys
from PIL import Image, ImageDraw
from tnft.brand import FORMATS
out, fs = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in fs]
W, H = ims[0].size; s = 0.4 if H > W else 0.5
tw, th = int(W * s), int(H * s); cols = 4 if H > W else 2
rows = (len(ims) + cols - 1) // cols
g = Image.new("RGB", (tw * cols, th * rows), "white")
safe = FORMATS["vertical" if H > W else "landscape"]["safe"]
for i, im in enumerate(ims):
    im = im.resize((tw, th)); d = ImageDraw.Draw(im)
    d.rectangle([v * s for v in safe], outline=(0, 160, 255), width=1)
    d.text((6, 6), fs[i].split("/")[-1], fill=(255, 0, 0))
    g.paste(im, ((i % cols) * tw, (i // cols) * th))
g.save(out, quality=85)
