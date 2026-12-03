"""Portadas de GTA VI sin versión oficial en alta: se reescalan con IA (Upscayl / Real-ESRGAN) a 1600x1600, el tamaño
de las oficiales de rockstargames.com/VI/music.

    python3 tools/upscale_vi.py [carpeta del proyecto]

- Oficiales (images/VI/covers/UI_ICON_*.jpg): se copian tal cual a assets/logos/GTA_VI/<ARCHIVO>.jpg.
- El resto (images/VI/logos/*-GTAVI-Icon-RadioWheel.png, 217 px del wiki): sin alfa, sin la columna oscura que sobra a la
  izquierda (217x216 -> 216x216), dos pasadas de x4 con digital-art-4x y Lanczos hacia abajo a 1600 -> JPEG.
  Los originales chicos quedan en images/VI/logos; los reescalados también en images/VI/covers-ai/.
- assets/logos/GTA_VI/covers.json dice, por emisora, de dónde sale la portada y si está reescalada con IA.

Necesita ~/Applications/Upscayl (AppImage extraída) y una GPU con Vulkan (la Intel integrada alcanza, ~3 s por imagen).
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
assets = root / "android/app/src/main/assets/logos/GTA_VI"
logos = root / "images/VI/logos"
covers = root / "images/VI/covers"
ai_dir = root / "images/VI/covers-ai"
upscayl = Path.home() / "Applications/Upscayl/resources"
MODEL, SIZE, QUALITY = "digital-art-4x", 1600, 92

# Archivo de la app <- portada oficial de Rockstar.
OFFICIAL = {
    "AFROBANK": "UI_ICON_AFROBANK_FM_RADIO_STATION.jpg", "BACKCOUNTRY": "UI_ICON_BACK_COUNTRY_RADIO_RADIO_STATION.jpg",
    "CIRCOLOCO": "UI_ICON_CIRCOLOCO_RECORDS_RADIO_RADIO_STATION.jpg", "COCOTEO": "UI_ICON_COCOTEO_FM_RADIO_STATION.jpg",
    "DIRTYSOUTH": "UI_ICON_DIRTY_SOUTH_CLASSICS_RADIO_STATION.jpg", "FLASH": "UI_ICON_FLASH_FM_RADIO_STATION_MEDIA.jpg",
    "CHAMBER": "UI_ICON_THE_CHAMBER_106_RADIO_STATION.jpg",
}
# Archivo de la app <- ícono chico (nombre en gta.wiki, sin "-GTAVI-Icon-RadioWheel.png").
SMALL = {
    "EMOTION": "Emotion983", "GLORIANA": "GlorianaBluesRadio", "HONEY": "HoneyFM", "KALEIDO": "KaleidoscopeFM",
    "LAOLA": "LaOla", "JAZZ": "LeonidaJazzRadio", "ONU": "RadioOnU", "STOCKYARD": "StockyardFM", "SYMPHONY": "SymphonyFM",
    "WIPE": "TheWipe", "VCFM": "ViceCityFM", "VCRR": "ViceCityRapRadio", "VROCK": "VRock", "WKTT": "WKTTTalkRadio",
    "WORLDWIDE": "WorldWideFM", "VAULT": "TheVaultRadio", "SNIPER": "TheSniperOfLaPerle", "THRILLBILLY": "ThrillbillyMudClubRadio",
}
SMALL_SOURCE = {"VAULT": "recorte de una captura del juego (images/VI/capturas)"}

manifest = {}
for stem, name in OFFICIAL.items():
    src = covers / name
    shutil.copyfile(src, assets / f"{stem}.jpg")
    w, h = Image.open(src).size
    manifest[stem] = {"file": f"{stem}.jpg", "aiUpscaled": False, "source": "rockstargames.com/VI/music", "original": f"{w}x{h}"}

ai_dir.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    for d in ("in", "p1", "p2"):
        (t / d).mkdir()
    sizes = {}
    for stem, key in SMALL.items():
        im = Image.open(logos / f"{key}-GTAVI-Icon-RadioWheel.png")
        sizes[stem] = im.size
        im = im.convert("RGB")  # las de contorno semitransparente (Sniper, Thrillbilly) quedan con su color de borde
        if im.width == im.height + 1:
            im = im.crop((1, 0, im.width, im.height))  # columna 0 oscura que sobra en los íconos de la rueda
        im.save(t / "in" / f"{stem}.png")
    for a, b in (("in", "p1"), ("p1", "p2")):
        subprocess.run([upscayl / "bin/upscayl-bin", "-i", t / a, "-o", t / b, "-m", upscayl / "models", "-n", MODEL, "-f", "png"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for stem, key in SMALL.items():
        im = Image.open(t / "p2" / f"{stem}.png").convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
        im.save(ai_dir / f"{key}-GTAVI-AI{SIZE}.jpg", quality=QUALITY)
        shutil.copyfile(ai_dir / f"{key}-GTAVI-AI{SIZE}.jpg", assets / f"{stem}.jpg")
        (assets / f"{stem}.png").unlink(missing_ok=True)
        w, h = sizes[stem]
        manifest[stem] = {"file": f"{stem}.jpg", "aiUpscaled": True,
                          "source": SMALL_SOURCE.get(stem, "gta.wiki (ícono de la rueda de radio del juego)"),
                          "original": f"{w}x{h}", "model": f"Upscayl {MODEL}, 2 pasadas x4, Lanczos a {SIZE}"}

(assets / "covers.json").write_text(json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=2) + "\n")
print(sum(not v["aiUpscaled"] for v in manifest.values()), "oficiales,", sum(v["aiUpscaled"] for v in manifest.values()), "con IA")
