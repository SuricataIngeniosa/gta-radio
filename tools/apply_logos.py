"""Copia los logos de images/<JUEGO>/logos a la app (assets/logos/<GAME>/<ARCHIVO>.png), con el lado largo en 1024 px,
y deja en assets/logos/<GAME>/covers.json de dónde sale cada uno y si está reescalado con IA.

Por emisora usa, en este orden: images/<JUEGO>/logos-hd/<ARCHIVO>.svg|png (versión en alta de gta.wiki), la versión
reescalada con IA images/<JUEGO>/logos-ai/<nombre>.png (tools/ai_upscale_logos.py) o el original de images/<JUEGO>/logos.
GTA VI: las portadas .jpg las pone tools/upscale_vi.py y acá se saltean.

Corre en el contenedor gtaradio-svg (cairosvg + Pillow): docker run --rm -v "$PWD":/p gtaradio-svg python /p/tools/apply_logos.py /p
"""
import io, json, sys
from pathlib import Path
import cairosvg
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from logo_sources import FOLDER, HD, MAP, SOURCE  # noqa: E402

root = Path(sys.argv[1])
out = root / "android/app/src/main/assets/logos"
SIZE = 1024
# Logos oscuros que se pierden sobre el fondo del botón: llevan un contorno blanco alrededor de toda la silueta.
WHITE_OUTLINE = {("GTA_IV", "LRR"), ("GTA_IV", "JAZZ"), ("GTA_IV", "LCHC"), ("GTA_IV", "PLR")}


def outline(im, color, frac):
    im = im.convert("RGBA")
    w = max(2, round(max(im.size) * frac))
    big = Image.new("RGBA", (im.width + 2 * w, im.height + 2 * w))
    big.paste(im, (w, w))
    a = big.getchannel("A").point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(2 * w + 1)).filter(ImageFilter.GaussianBlur(0.8))
    res = Image.new("RGBA", big.size, color + (0,)); res.putalpha(a)
    res.alpha_composite(big)
    return res


def clear_faint_edges(im, depth=3):
    """Borra líneas tenues pegadas al borde (alfa < 128 en toda la línea), como la columna suelta del WCTR de SA en gta.wiki."""
    a = im.getchannel("A")
    w, h = im.size
    for i in range(depth):
        for box in ((0, i, w, i + 1), (0, h - 1 - i, w, h - i), (i, 0, i + 1, h), (w - 1 - i, 0, w - i, h)):
            if 0 < a.crop(box).getextrema()[1] < 128:
                a.paste(0, box)
    im.putalpha(a)
    return im


def load(f: Path):
    if f.suffix == ".svg":
        return Image.open(io.BytesIO(cairosvg.svg2png(url=str(f), output_width=SIZE))).convert("RGBA")
    im = Image.open(f)
    return im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")


for game, m in MAP.items():
    g = root / "images" / FOLDER[game]
    (out / game).mkdir(parents=True, exist_ok=True)
    done, manifest = set(), {}
    for f in sorted((g / "logos").iterdir()):
        stem = m.get(f.stem.split("-GTA")[0])
        if not stem:
            print(f"  (sin emisora en la app: {f.name})"); continue
        if (out / game / f"{stem}.jpg").exists():
            done.add(stem); continue  # portada de GTA VI (tools/upscale_vi.py)
        hd = next((p for p in (g / "logos-hd" / f"{stem}.svg", g / "logos-hd" / f"{stem}.png") if p.exists()), None)
        ai = g / "logos-ai" / f"{f.stem}.png"
        src = hd or (ai if ai.exists() else f)
        im = load(src)
        orig = Image.open(f).size if f.suffix != ".svg" else None
        if game == "GTA_VI" and im.mode == "RGBA" and sum(v >= 250 for v in im.getchannel("A").getdata()) > 0.97 * im.width * im.height:
            im = im.convert("RGB")  # portada cuadrada con el contorno semitransparente: sin alfa, ocupa todo el botón
        if im.mode == "RGBA":
            im = clear_faint_edges(im)
        if im.mode == "RGBA" and im.getbbox():
            im = im.crop(im.getchannel("A").getbbox() or im.getbbox())
        if game == "GTA_IV" and im.mode == "RGB" and max(im.getpixel((1, 1))) < 30:
            # Logo sobre un rectángulo negro (The Journey): el negro que toca el borde pasa a transparente.
            im = im.convert("RGBA")
            ImageDraw.floodfill(im, (0, 0), (0, 0, 0, 0), thresh=40)
            im = im.crop(im.getchannel("A").getbbox())
        if game == "GTA_V" and stem == "EASTLOS":
            # Cuadrado amarillo: se recorta al círculo inscripto (el texto entra), como los demás logos de V.
            im = im.convert("RGBA"); side = min(im.size)
            im = im.crop(((im.width - side) // 2, (im.height - side) // 2, (im.width + side) // 2, (im.height + side) // 2))
            mask = Image.new("L", (side * 4, side * 4)); ImageDraw.Draw(mask).ellipse((0, 0, side * 4 - 1, side * 4 - 1), fill=255)
            im.putalpha(mask.resize((side, side), Image.LANCZOS))
        if game == "SAN_ANDREAS" and hd:
            im = outline(im, (0, 0, 0), 0.02)  # como las calcomanías de la lámina, que traen el contorno negro
        if (game, stem) in WHITE_OUTLINE:
            im = outline(im, (255, 255, 255), 0.018)
        im.thumbnail((SIZE, SIZE), Image.LANCZOS)
        im.save(out / game / f"{stem}.png", optimize=True)
        done.add(stem)
        if hd:
            info = {"aiUpscaled": False, "source": f"gta.wiki {HD[game][stem]}"}
        else:
            info = {"aiUpscaled": src == ai, "source": SOURCE[game]}
            if orig:
                info["original"] = f"{orig[0]}x{orig[1]}"
            if src == ai:
                info["model"] = "Upscayl digital-art-4x (tools/ai_upscale_logos.py)"
        manifest[stem] = {"file": f"{stem}.png", **info}
    if game != "GTA_VI":
        (out / game / "covers.json").write_text(json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=2) + "\n")
    print(game, len(done), "logos; sin logo:", sorted(set(m.values()) - done))
