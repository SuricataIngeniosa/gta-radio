"""Reescala con IA (Upscayl / Real-ESRGAN) los logos de III, VC, SA e IV que no llegan a 1024 px y no tienen versión
en alta (images/<JUEGO>/logos-hd/). Deja images/<JUEGO>/logos-ai/<mismo nombre>.png, con el lado largo en 1024; después
tools/apply_logos.py los prefiere al original chico y los marca en covers.json.

    python3 tools/ai_upscale_logos.py

Necesita ~/Applications/Upscayl (AppImage extraída) y Vulkan (la GPU integrada alcanza). GTA VI va aparte
(tools/upscale_vi.py) y V no hace falta: son todos SVG.
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from logo_sources import MAP, FOLDER  # noqa: E402

root = Path(__file__).resolve().parents[1]
upscayl = Path.home() / "Applications/Upscayl/resources"
MODEL, TARGET = "digital-art-4x", 1024


def upscale(src: Path, dst: Path, passes: int):
    with tempfile.TemporaryDirectory() as t:
        cur = Path(t) / "0"; cur.mkdir()
        shutil.copyfile(src, cur / "x.png")
        for i in range(passes):
            nxt = Path(t) / str(i + 1); nxt.mkdir()
            subprocess.run([upscayl / "bin/upscayl-bin", "-i", cur, "-o", nxt, "-m", upscayl / "models", "-n", MODEL, "-f", "png"],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            cur = nxt
        im = Image.open(cur / "x.png")
        im.thumbnail((TARGET, TARGET), Image.LANCZOS)
        im.save(dst, optimize=True)


for game, m in MAP.items():
    if game in ("GTA_VI", "GTA_V"):
        continue  # VI: tools/upscale_vi.py; V: todos SVG
    g = root / "images" / FOLDER[game]
    hd = {f.stem for f in (g / "logos-hd").glob("*")} if (g / "logos-hd").is_dir() else set()
    (g / "logos-ai").mkdir(exist_ok=True)
    for f in sorted((g / "logos").iterdir()):
        stem = m.get(f.stem.split("-GTA")[0])
        if not stem or stem in hd or f.suffix.lower() != ".png":
            continue
        w, h = Image.open(f).size
        if max(w, h) >= TARGET:
            continue
        dst = g / "logos-ai" / f"{f.stem}.png"
        if dst.exists():
            continue
        passes = 1 if max(w, h) * 4 >= TARGET else 2
        upscale(f, dst, passes)
        print(f"{game} {stem}: {w}x{h} -> {Image.open(dst).size} ({passes} pasada{'s' if passes > 1 else ''})")
