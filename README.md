# Mon Poulet Frais — Page des prix

Page statique hébergée sur GitHub Pages : https://ddicko.github.io/mon-poulet-frais/

## Modifier un prix ou un produit
Dans `index.html`, cherchez `const PRODUITS = [` (en bas du fichier) et changez `prix`.
Puis : `git commit -am "Nouveaux prix" && git push` — en ligne en ~1 minute.
Les photos des produits sont dans `assets/produits/<id>.jpg`.

## Fichiers
- `index.html` : la page (prix, panier, commande WhatsApp au 77 53 22 53)
- `assets/` : logo, affiche, photos des produits, image d'aperçu pour le partage
- `generer_qrcode.py` : régénère `qrcode_prix_mon_poulet_frais.png`
  (`pip install "qrcode[pil]" && python generer_qrcode.py`)
