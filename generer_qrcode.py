"""Génère le QR code (vert, logo au centre) qui pointe vers la page des prix.

Usage : pip install "qrcode[pil]" && python generer_qrcode.py [URL]
"""
import sys
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).parent
URL = sys.argv[1] if len(sys.argv) > 1 else "https://ddicko.github.io/mon-poulet-frais/"
VERT = (31, 107, 44)
LEGENDE = "Scannez : nos prix Mon Poulet Frais"

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=30, border=3)
qr.add_data(URL)
qr.make(fit=True)
img = qr.make_image(fill_color=VERT, back_color="white").convert("RGBA")
W, H = img.size

# Logo au centre dans un disque blanc (≈ 22 % de la largeur : OK avec la correction H)
logo = Image.open(ICI / "assets" / "logo.png").convert("RGBA")
taille = int(W * 0.22)
logo = logo.resize((taille, taille), Image.LANCZOS)
marge = int(taille * 0.08)
disque = Image.new("RGBA", (taille + 2 * marge,) * 2, (0, 0, 0, 0))
d = ImageDraw.Draw(disque)
d.ellipse((0, 0, disque.width - 1, disque.height - 1), fill="white", outline=VERT, width=max(4, marge // 3))
disque.alpha_composite(logo, (marge, marge))
img.alpha_composite(disque, ((W - disque.width) // 2, (H - disque.height) // 2))

# Légende sous le QR code
bas = int(W * 0.14)
final = Image.new("RGBA", (W, H + bas), "white")
final.alpha_composite(img, (0, 0))
try:
    police = ImageFont.truetype("DejaVuSans-Bold.ttf", int(W * 0.04))
except OSError:
    police = ImageFont.load_default()
d = ImageDraw.Draw(final)
tw = d.textlength(LEGENDE, font=police)
d.text(((W - tw) / 2, H + bas * 0.15), LEGENDE, fill=VERT, font=police)

sortie = ICI / "qrcode_prix_mon_poulet_frais.png"
final.convert("RGB").save(sortie)
print(f"QR code -> {sortie}  ({URL})")
