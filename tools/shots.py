#!/usr/bin/env python3
"""Render the four judge screenshots from the live game (headless
Chromium, ?shot= states). Cover is the full sheet; the three
below are distinct zoomed crops of the live board (shade
recovery left, gate run right, smoke-sniffer centre) so each
bottom shot reads at thumbnail size. Assembles contact sheet."""
import glob, os, subprocess, sys
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
chrome = sorted(glob.glob(os.path.expanduser(
    "~/.cache/ms-playwright/chromium-*/chrome-linux/chrome")))[-1]
# (state, out, crop box or None for full frame)
shots = [("cover", "1-shadow-arrives-first.jpg", None),
         ("recovery", "2-break-the-line.jpg", (110, 148, 862, 618)),
         ("gate", "3-gate-run.jpg", (504, 148, 1256, 618)),
         ("smoke", "4-smoke-sniffer.jpg", (264, 148, 1016, 618))]
os.makedirs(os.path.join(root, "screenshots"), exist_ok=True)
for name, out, crop in shots:
    png = f"/tmp/vm44-{name}.png"
    subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox",
                    "--hide-scrollbars", "--window-size=1280,887",
                    "--virtual-time-budget=4000", f"--screenshot={png}",
                    f"http://127.0.0.1:8944/index.html?shot={name}"],
                   check=True, capture_output=True)
    im = Image.open(png).crop((0, 0, 1280, 800)).convert("RGB")
    if crop:
        im = im.crop(crop).resize((1280, 800), Image.LANCZOS)
    im.save(os.path.join(root, "screenshots", out), quality=82)
    print(out, im.size, os.path.getsize(os.path.join(root, "screenshots", out)))
cover = Image.open(os.path.join(root, "screenshots", shots[0][1])).resize((768, 480))
sheet = Image.new("RGB", (768, 640), "white")
sheet.paste(cover, (0, 0))
for i, (_, out, _) in enumerate(shots[1:]):
    sheet.paste(Image.open(os.path.join(root, "screenshots", out)).resize((256, 160)),
                (i * 256, 480))
dest = sys.argv[1] if len(sys.argv) > 1 else "/tmp/vm44-sheet.jpg"
sheet.save(dest, quality=88)
sheet.resize((384, 320)).save(dest.replace(".jpg", "-shrink.jpg"), quality=88)
print("sheet", dest)
