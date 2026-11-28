"""Gera peças de uma campanha editorial orgânica a partir de campanha.json."""
import csv
import json
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "artes"
PALETTES = [
    ("#163D37", "#F6F0DE", "#F7AC79"),
    ("#23334C", "#F2ECE1", "#A8CEE4"),
    ("#4C2C3B", "#F7EDDE", "#EDBC82"),
]


def font(name, size):
    return ImageFont.truetype(name + ".ttf", size)


def lines(draw, text, face, width):
    line = ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        if line and draw.textlength(candidate, font=face) > width:
            yield line
            line = word
        else:
            line = candidate
    if line:
        yield line


def render(book, pin, palette, out):
    ink, paper, accent = palette
    image = Image.new("RGB", (1000, 1500), paper)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 1000, 715), fill=ink)
    sans = "DejaVuSans"
    serif = "DejaVuSerif"
    d.text((64, 65), "CADERNO DE IMÓVEIS", font=font(sans, 27), fill=accent)
    d.line((65, 125, 930, 125), fill=accent, width=2)
    # Desenho editorial original de uma planta, sem reproduzir a capa da obra.
    for rect in [(660, 164, 930, 308), (660, 164, 757, 248),
                 (757, 164, 851, 200), (851, 164, 930, 242)]:
        d.rectangle(rect, outline=accent, width=3)
    d.line((692, 275, 737, 275), fill=accent, width=3)
    size = 85
    while max(d.textlength(t, font=font(serif, size)) for t in pin["headline"]) > 870:
        size -= 1
    for i, title in enumerate(pin["headline"]):
        d.text((60, 350 + i * 113), title, font=font(serif, size), fill=paper)
    d.text((66, 640), pin["label"], font=font(sans, 30), fill=accent)
    y = 775
    body = font(sans, 34)
    for paragraph in pin["prompt"]:
        for line in lines(d, paragraph, body, 850):
            d.text((66, y), line, font=body, fill=ink)
            y += 50
        y += 24
    if y > 1195:
        raise ValueError("Texto longo demais para a arte: " + pin["id"])
    d.line((65, 1210, 935, 1210), fill=ink, width=2)
    d.text((65, 1250), "LEITURA RECOMENDADA", font=font(sans, 23), fill=ink)
    y = 1300
    for line in lines(d, book, font(serif, 43), 860):
        d.text((63, y), line, font=font(serif, 43), fill=ink)
        y += 54
    d.text((65, 1430), "E-book em português   /   Apple Books", font=font(sans, 27), fill=ink)
    image.quantize(colors=64).save(out, optimize=True)


def main():
    campaign = json.loads((ROOT / "campanha.json").read_text(encoding="utf-8"))
    if urlparse(campaign["url"]).scheme != "https":
        raise ValueError("Informe um link HTTPS para a edição.")
    ASSETS.mkdir(exist_ok=True)
    pins = campaign["pins"]
    ids = [pin["id"] for pin in pins]
    if len(ids) != len(set(ids)) or any(not s or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in s) for s in ids):
        raise ValueError("Cada Pin precisa de um identificador único em minúsculas, números e hífens.")
    with (ROOT / "fila.csv").open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["id", "titulo", "descricao", "destino", "imagem", "idioma", "mercado"])
        for index, pin in enumerate(pins):
            if len(pin["title"]) > 100 or len(pin["description"]) > 500:
                raise ValueError("Revise o tamanho do título ou da legenda: " + pin["id"])
            path = ASSETS / (pin["id"] + ".png")
            render(campaign["book"], pin, PALETTES[index % len(PALETTES)], path)
            writer.writerow([pin["id"], pin["title"], pin["description"], campaign["url"],
                             path.relative_to(ROOT), campaign["language"], campaign["territory"]])


if __name__ == "__main__":
    main()
