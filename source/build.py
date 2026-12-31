"""Render the banner and the README cards. Needs Google Chrome and Pillow."""
import concurrent.futures, io, json, pathlib, subprocess, tempfile, urllib.request
from PIL import Image
here = pathlib.Path(__file__).resolve().parent
# Change the folder name (and the README paths) when images change, so GitHub cannot serve cached old ones.
out = here.parent / "assets" / "v3"
(out / "cards").mkdir(parents=True, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
APPS = {"odolog": 6831119234, "doodlumi": 6819695419, "prism": 6829668037,
        "atlantis-rising": 6829901141, "card-zone": 6835166200, "lamplight-words": 6831906542}

def shot(page, mode, size, target):
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tempfile.gettempdir()}/profile-readme-{mode}", "--hide-scrollbars", "--force-device-scale-factor=3",
        "--default-background-color=00000000", f"--window-size={size}", "--virtual-time-budget=6000",
        f"--screenshot={target}", f"file://{here}/{page}#{mode}"],
        check=True, timeout=50, stderr=subprocess.DEVNULL)

ids = ",".join(map(str, APPS.values()))
found = json.load(urllib.request.urlopen(f"https://itunes.apple.com/lookup?id={ids}", timeout=20))["results"]
urls = {a["trackId"]: a["artworkUrl512"] for a in found}
# New icons that are not on the App Store yet; remove an entry once its update is live.
LOCAL = {"card-zone": pathlib.Path.home() / "Projects/CardCombo/CardCombo/Assets.xcassets/AppIcon.appiconset/icon-1024.png"}
for name, app_id in APPS.items():
    raw = LOCAL[name].read_bytes() if name in LOCAL else urllib.request.urlopen(urls[app_id], timeout=20).read()
    icon = Image.open(io.BytesIO(raw)).convert("RGB")
    icon.resize((288, 288), Image.LANCZOS).save(here / "img" / f"{name}.png", optimize=True)

names = [*APPS, "mezario", "templates"]
def render(mode):
    shot("banner.html", mode, "846,248", out / f"banner-{mode}.png")
    with tempfile.TemporaryDirectory() as tmp:
        shot("cards.html", mode, "846,912", f"{tmp}/sheet.png")
        sheet = Image.open(f"{tmp}/sheet.png").convert("RGBA")
    # Each row is cut in half, so the gap between two cards is part of the images.
    for i, name in enumerate(names):
        top, height = (i // 2 * 360, 360) if i < 6 else (1080, 960)
        left = i % 2 * 1269
        sheet.crop((left, top, left + 1269, top + height)).save(out / "cards" / f"{name}-{mode}.webp", quality=90)
    sheet.crop((0, 2040, 2538, 2736)).save(out / "cards" / f"stack-{mode}.webp", quality=90)

with concurrent.futures.ThreadPoolExecutor(2) as pool:
    list(pool.map(render, ("light", "dark")))
