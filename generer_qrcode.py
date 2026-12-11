"""Génère le QR code personnalisé Mon Poulet Frais (carte aux couleurs de la marque).

Usage : pip install "qrcode[pil]" && python generer_qrcode.py [URL]
"""
import sys
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ICI = Path(__file__).parent
URL = sys.argv[1] if len(sys.argv) > 1 else "https://ddicko.github.io/mon-poulet-frais/"
SORTIE = ICI / "qrcode_prix_mon_poulet_frais.png"

VERT_FONCE = (18, 74, 27)
VERT = (31, 107, 44)
VERT_CLAIR = (46, 139, 62)
JAUNE = (255, 225, 77)
ROUGE_CRETE = (178, 34, 34)
BLANC = (255, 255, 255)
WHATSAPP = (37, 211, 102)


def police(taille, italique=False):
    noms = (["NotoSans-BoldItalic.ttf", "DejaVuSans-BoldOblique.ttf"] if italique else []) + [
        "NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"]
    for nom in noms:
        for dossier in ["", "/usr/share/fonts/truetype/noto/", "/usr/share/fonts/truetype/dejavu/"]:
            try:
                return ImageFont.truetype(dossier + nom, taille)
            except OSError:
                pass
    return ImageFont.load_default(taille)


def degrade(taille, haut, bas):
    """Dégradé vertical."""
    w, h = taille
    img = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        img.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(haut, bas)))
    return img.resize((w, h))


def texte_centre(d, y, txt, fnt, fill, W, ombre=None):
    tw = d.textlength(txt, font=fnt)
    x = (W - tw) / 2
    if ombre:
        d.text((x + 4, y + 4), txt, font=fnt, fill=ombre)
    d.text((x, y), txt, font=fnt, fill=fill)


# ---------- 1. Le QR code stylisé ----------
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0)
qr.add_data(URL)
qr.make(fit=True)
M = qr.get_matrix()
n = len(M)
B = 34                                   # taille d'un module en pixels
Q = n * B
masque = Image.new("L", (Q, Q), 0)       # où sont les modules foncés
dm = ImageDraw.Draw(masque)


def dans_oeil(r, c):
    return any(r0 <= r < r0 + 7 and c0 <= c < c0 + 7 for r0, c0 in [(0, 0), (0, n - 7), (n - 7, 0)])


# zone réservée au logo (aucun module dessiné dessous)
logo_mod = int(n * 0.26) | 1
l0 = (n - logo_mod) // 2

for r in range(n):
    for c in range(n):
        if not M[r][c] or dans_oeil(r, c):
            continue
        if l0 <= r < l0 + logo_mod and l0 <= c < l0 + logo_mod:
            continue
        x, y = c * B, r * B
        p = int(B * 0.06)
        dm.rounded_rectangle((x + p, y + p, x + B - p, y + B - p), radius=B * 0.38, fill=255)

# couleur des modules : dégradé diagonal vert foncé -> vert
fond_mod = degrade((2 * Q, 2 * Q), VERT_FONCE, VERT_CLAIR).rotate(45).crop((Q // 2, Q // 2, Q // 2 + Q, Q // 2 + Q))
qr_img = Image.new("RGB", (Q, Q), BLANC)
qr_img.paste(fond_mod, (0, 0), masque)

# yeux (coins) : cadre arrondi vert foncé + centre rouge crête de coq
d = ImageDraw.Draw(qr_img)
for r0, c0 in [(0, 0), (0, n - 7), (n - 7, 0)]:
    x, y = c0 * B, r0 * B
    d.rounded_rectangle((x, y, x + 7 * B, y + 7 * B), radius=B * 2.2, fill=VERT_FONCE)
    d.rounded_rectangle((x + B, y + B, x + 6 * B, y + 6 * B), radius=B * 1.5, fill=BLANC)
    d.rounded_rectangle((x + 2 * B, y + 2 * B, x + 5 * B, y + 5 * B), radius=B * 1.0, fill=ROUGE_CRETE)

# logo au centre dans un disque blanc cerclé de jaune
logo = Image.open(ICI / "assets" / "logo.png").convert("RGBA")
lt = logo_mod * B
disque = Image.new("RGBA", (lt, lt), (0, 0, 0, 0))
dd = ImageDraw.Draw(disque)
dd.ellipse((0, 0, lt - 1, lt - 1), fill=BLANC, outline=JAUNE, width=int(B * 0.45))
marge = int(B * 0.6)
disque.alpha_composite(logo.resize((lt - 2 * marge,) * 2, Image.LANCZOS), (marge, marge))
qr_img = qr_img.convert("RGBA")
qr_img.alpha_composite(disque, (l0 * B, l0 * B))

# ---------- 2. La carte ----------
W, H = 1400, 2130
carte = degrade((W, H), VERT_CLAIR, VERT_FONCE).convert("RGBA")
d = ImageDraw.Draw(carte)

# en-tête : logo + nom + slogan
entete_logo = logo.resize((230, 230), Image.LANCZOS)
cercle = Image.new("RGBA", (250, 250), (0, 0, 0, 0))
ImageDraw.Draw(cercle).ellipse((0, 0, 249, 249), fill=BLANC)
cercle.alpha_composite(entete_logo, (10, 10))
carte.alpha_composite(cercle, ((W - 250) // 2, 40))
texte_centre(d, 300, "MON POULET", police(96), BLANC, W, ombre=VERT_FONCE)
texte_centre(d, 400, "FRAIS", police(120, italique=True), JAUNE, W, ombre=VERT_FONCE)
texte_centre(d, 545, "La qualité à petit prix !", police(52, italique=True), BLANC, W)

# panneau blanc avec ombre portée qui contient le QR
pad = 50
qr_aff = 960
px, py = (W - qr_aff - 2 * pad) // 2, 650
pw, ph = qr_aff + 2 * pad, qr_aff + 2 * pad
ombre = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(ombre).rounded_rectangle((px + 10, py + 16, px + pw + 10, py + ph + 16), 60, fill=(0, 0, 0, 110))
carte.alpha_composite(ombre.filter(ImageFilter.GaussianBlur(18)))
d = ImageDraw.Draw(carte)
d.rounded_rectangle((px, py, px + pw, py + ph), 60, fill=BLANC, outline=JAUNE, width=10)
carte.alpha_composite(qr_img.resize((qr_aff, qr_aff), Image.LANCZOS), (px + pad, py + pad))

# bandeau jaune "scannez"
by = py + ph + 45
d.rounded_rectangle((120, by, W - 120, by + 120), 60, fill=JAUNE)
f = police(60)
txt = "SCANNEZ POUR VOIR NOS PRIX"
d.text(((W - d.textlength(txt, font=f)) / 2, by + 22), txt, font=f, fill=VERT_FONCE)

# pastille WhatsApp + numéro
wy = by + 165
f = police(64)
txt = "WhatsApp : 77 53 22 53"
tw = d.textlength(txt, font=f)
bulle = 76
x0 = (W - tw - bulle - 25) / 2
d.ellipse((x0, wy, x0 + bulle, wy + bulle), fill=WHATSAPP)
d.polygon([(x0 + 10, wy + bulle - 2), (x0 + 6, wy + bulle + 14), (x0 + 28, wy + bulle - 8)], fill=WHATSAPP)
fp = police(40)
d.text((x0 + bulle / 2, wy + bulle / 2), "W", font=fp, fill=BLANC, anchor="mm")
d.text((x0 + bulle + 25, wy - 2), txt, font=f, fill=BLANC)

texte_centre(d, wy + 110, "Kalaban Coura ACI  •  Livraison partout à Bamako", police(42), JAUNE, W)

carte.convert("RGB").save(SORTIE, quality=95)
print(f"QR code -> {SORTIE}  ({URL})")
