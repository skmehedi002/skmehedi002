"""Render the banner and the README cards. Needs Google Chrome and Pillow."""
import concurrent.futures, io, json, pathlib, subprocess, tempfile, urllib.request
from PIL import Image
here = pathlib.Path(__file__).resolve().parent
out = here.parent / "assets"
(out / "cards").mkdir(parents=True, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
APPS = {"odolog": 6831119234, "doodlumi": 6819695419, "prism": 6829668037,
        "atlantis-rising": 6829901141, "card-zone": 6835166200, "lamplight-words": 6831906542}

def shot(page, mode, size, target):
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tempfile.gettempdir()}/profile-readme-{mode}", "--hide-scrollbars", "--force-device-scale-factor=2",
        "--default-background-color=00000000", f"--window-size={size}", "--virtual-time-budget=6000",
        f"--screenshot={target}", f"file://{here}/{page}#{mode}"],
        check=True, timeout=50, stderr=subprocess.DEVNULL)

ids = ",".join(map(str, APPS.values()))
found = json.load(urllib.request.urlopen(f"https://itunes.apple.com/lookup?id={ids}", timeout=20))["results"]
urls = {a["trackId"]: a["artworkUrl512"] for a in found}
for name, app_id in APPS.items():
    icon = Image.open(io.BytesIO(urllib.request.urlopen(urls[app_id], timeout=20).read())).convert("RGB")
    icon.resize((288, 288), Image.LANCZOS).save(here / "img" / f"{name}.png", optimize=True)

names = [*APPS, "mezario", "templates"]
def render(mode):
    shot("banner.html", mode, "1280,400", out / f"banner-{mode}.png")
    with tempfile.TemporaryDirectory() as tmp:
        shot("cards.html", mode, "1278,1620", f"{tmp}/sheet.png")
        sheet = Image.open(f"{tmp}/sheet.png").convert("RGBA")
    # Each row is cut in half, so the gap between two cards is part of the images.
    for i, name in enumerate(names):
        top, height = (i // 2 * 440, 440) if i < 6 else (1320, 1040)
        left = i % 2 * 1278
        sheet.crop((left, top, left + 1278, top + height)).save(out / "cards" / f"{name}-{mode}.webp", quality=90)
    sheet.crop((0, 2360, 2556, 3240)).save(out / "cards" / f"stack-{mode}.webp", quality=90)

with concurrent.futures.ThreadPoolExecutor(2) as pool:
    list(pool.map(render, ("light", "dark")))
