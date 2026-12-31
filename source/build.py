"""Render the banners and round the App Store icons. Needs Google Chrome and Pillow."""
import io, json, pathlib, subprocess, urllib.request
from PIL import Image, ImageDraw
here = pathlib.Path(__file__).resolve().parent
out = here.parent / "assets"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for mode in ("light", "dark"):
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=2",
        "--default-background-color=00000000", "--window-size=1280,400", "--virtual-time-budget=6000",
        f"--screenshot={out}/banner-{mode}.png", f"file://{here}/banner.html#{mode}"],
        check=True, timeout=50, stderr=subprocess.DEVNULL)
APPS = {"doodlumi": 6819695419, "odolog": 6831119234, "prism": 6829668037,
        "atlantis-rising": 6829901141, "card-zone": 6835166200, "lamplight-words": 6831906542}
ids = ",".join(map(str, APPS.values()))
found = json.load(urllib.request.urlopen(f"https://itunes.apple.com/lookup?id={ids}", timeout=20))["results"]
urls = {a["trackId"]: a["artworkUrl512"] for a in found}
for name, app_id in APPS.items():
    icon = Image.open(io.BytesIO(urllib.request.urlopen(urls[app_id], timeout=20).read())).convert("RGB")
    mask = Image.new("L", (1024, 1024))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 1023, 1023), 230, fill=255)
    icon = icon.resize((144, 144), Image.LANCZOS)
    icon.putalpha(mask.resize((144, 144), Image.LANCZOS))
    icon.save(out / "apps" / f"{name}.png", optimize=True)
