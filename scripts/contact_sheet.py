"""contact_sheet.py — tile PNG stills into one labelled sheet for quick visual review.
Usage: python contact_sheet.py stills_dir out.png [cols=4]   (needs Pillow)"""
import glob, os, sys
from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
files = sorted(glob.glob(os.path.join(d, "*.png")))
if not files:
    sys.exit("no PNG files in " + d)
ims = [Image.open(f).convert("RGB") for f in files]
tw = 360; th = int(ims[0].height * tw / ims[0].width); pad = 26
rows = -(-len(ims) // cols)
sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + pad + 8) + 8), (20, 20, 20))
dr = ImageDraw.Draw(sheet)
for i, (im, f) in enumerate(zip(ims, files)):
    x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + pad + 8)
    dr.text((x, y + 6), os.path.basename(f)[:-4], fill=(230, 230, 230))
    sheet.paste(im.resize((tw, th)), (x, y + pad))
sheet.save(out); print("saved", out, len(ims), "frames")
