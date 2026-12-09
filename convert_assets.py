#!/usr/bin/env python3
"""Converte as imagens do projeto Godot original em arrays C (ARGB 0xAARRGGBB)."""
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "assets_src")
OUT = os.path.join(HERE, "..", "source")

# nome, arquivo, (largura, altura) alvo ou None p/ recorte+escala especial
ITEMS = [
    ("car",    "RedCar.png",  (128, 64)),
    ("wheel",  "Wheel.png",   (34, 34)),
    ("head",   "Head.png",    (30, 30)),
    ("body",   "Body.png",    (22, 22)),
    ("coin5",  "Coin5.png",   (26, 26)),
    ("coin10", "Coin10.png",  (26, 26)),
    ("coin25", "Coin25.png",  (26, 26)),
    ("coin50", "Coin50.png",  (26, 26)),
    ("fuel",   "Fuel.png",    (32, 32)),
    ("dirt",   "DirtBG.png",  (64, 64)),
    ("grass",  "Grass.png",   (32, 32)),
    ("clouds", "Clouds.png",  None),
]

def load(name, size):
    im = Image.open(os.path.join(SRC, name)).convert("RGBA")
    if size is None:  # nuvens: recorta ao conteudo e reduz
        bbox = im.getchannel("A").getbbox()
        im = im.crop(bbox)
        w = 520
        h = max(1, round(im.height * w / im.width))
        im = im.resize((w, h), Image.LANCZOS)
        pad = Image.new("RGBA", (w + 120, h), (0, 0, 0, 0))
        pad.paste(im, (60, 0))
        return pad
    # pre-multiplica para evitar halo branco ao reduzir
    r, g, b, a = im.split()
    from PIL import ImageChops
    pm = Image.merge("RGBA", (ImageChops.multiply(r, a), ImageChops.multiply(g, a), ImageChops.multiply(b, a), a))
    pm = pm.resize(size, Image.LANCZOS)
    px = pm.load()
    out = Image.new("RGBA", size)
    po = out.load()
    for y in range(size[1]):
        for x in range(size[0]):
            r, g, b, a = px[x, y]
            if a:
                r, g, b = min(255, r * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a)
            po[x, y] = (r, g, b, a)
    return out

def main():
    c = ['#include "assets.h"', ""]
    h = ["#ifndef ASSETS_H", "#define ASSETS_H", "#include <stdint.h>",
         "typedef struct { int w, h; const uint32_t *px; } Img;"]
    for key, fname, size in ITEMS:
        im = load(fname, size)
        w, hh = im.size
        data = [(a << 24) | (r << 16) | (g << 8) | b for (r, g, b, a) in im.getdata()]
        c.append(f"static const uint32_t {key}_px[{w*hh}] = {{")
        for i in range(0, len(data), 12):
            c.append("  " + ",".join(f"0x{v:08X}" for v in data[i:i+12]) + ",")
        c.append("};")
        c.append(f"const Img img_{key} = {{ {w}, {hh}, {key}_px }};")
        c.append("")
        h.append(f"extern const Img img_{key};")
    h.append("#endif")
    open(os.path.join(OUT, "assets.c"), "w").write("\n".join(c))
    open(os.path.join(OUT, "assets.h"), "w").write("\n".join(h) + "\n")
    # icone do PKG (320x176)
    ic = Image.new("RGBA", (320, 176), (74, 168, 235, 255))
    for y in range(176):
        t = y / 175
        for x in range(320):
            ic.putpixel((x, y), (int(74 + 120 * t), int(168 + 60 * t), int(235 + 15 * t), 255))
    ic.paste(Image.new("RGBA", (320, 40), (92, 64, 36, 255)), (0, 136))
    ic.paste(Image.new("RGBA", (320, 10), (110, 170, 40, 255)), (0, 130))
    car = Image.open(os.path.join(SRC, "RedCar.png")).convert("RGBA").resize((224, 112), Image.LANCZOS)
    wh = Image.open(os.path.join(SRC, "Wheel.png")).convert("RGBA").resize((52, 52), Image.LANCZOS)
    ic.alpha_composite(car, (48, 34))
    ic.alpha_composite(wh, (78, 100))
    ic.alpha_composite(wh, (190, 100))
    ic.convert("RGB").save(os.path.join(HERE, "..", "ICON0.PNG"))
    print("ok")

main()
