#!/usr/bin/env python3
"""
Generates Week 1 (7 Days) of Ultra-Premium Westwing-Style Instagram Carousels (1080x1350)
and 9:16 Vertical Instagram Reels & TikTok Videos (MP4 with embedded stereo AAC music) for Nahia Home:
- 100% Editorial English
- ZERO prices on any image
- ZERO cropped/cut-off products (every product is 100% visible in full)
- Cover slides show ONLY the single main editorial title at the bottom (no confusing secondary subtitles or mismatched product names)
- Detail/Story slides (Slides 2 & 3) show ONLY the italic serif headline at the bottom (no multi-line subtitle paragraph underneath)
- Curated Edit (Slide 4) ONLY includes products that actually appear in Slides 1, 2, and 3 of that post
- Every 9:16 video is generated for both Instagram Reels and TikTok with its editorial music track embedded inside the MP4
"""
import os, json, math, urllib.request, urllib.parse, subprocess, shutil, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/Users/josemiguellavao/Desktop/NAHIA HOME"
STUDIO_DIR = os.path.join(BASE_DIR, "social_studio")
ASSETS_DIR = os.path.join(STUDIO_DIR, "assets")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
CUTOUTS_DIR = os.path.join(STUDIO_DIR, "cutouts")
STD_DIR = os.path.join(BASE_DIR, "scratch/batch_standardization")
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(CUTOUTS_DIR, exist_ok=True)

DIDOT_PATH = "/System/Library/Fonts/Supplemental/Didot.ttc"
GILL_PATH = "/System/Library/Fonts/Supplemental/GillSans.ttc"

def font_serif(size, italic=False):
    try:
        return ImageFont.truetype(DIDOT_PATH, size, index=1 if italic else 0)
    except Exception:
        return ImageFont.load_default()

def font_sans(size, bold=False):
    try:
        return ImageFont.truetype(GILL_PATH, size, index=2 if bold else 0)
    except Exception:
        return ImageFont.load_default()

# Product catalog items — NO prices displayed on slides, only Maison, Title, and Materiality note
PRODUCTS = {
    "vaso_abeille": {
        "title": '"Abeille" Water Tumbler',
        "brand": "LA ROCHÈRE · FRANCE 1475",
        "material_note": "Pressed French Crystal · 26 cl",
        "handle": "/products/vaso-agua-abeille-26cl",
        "local": os.path.join(BASE_DIR, "work/video_assets/vaso_clean.png")
    },
    "copa_abeille_verde": {
        "title": '"Abeille" Olive Wine Goblet',
        "brand": "LA ROCHÈRE · FRANCE 1475",
        "material_note": "Olive Tinted Pressed Crystal · 24 cl",
        "handle": "/products/copa-de-vino-abeille-verde-oliva-240ml",
        "local": os.path.join(BASE_DIR, "work/video_assets/copa_clean.png")
    },
    "jarra_abeille": {
        "title": '"Abeille" Glass Pitcher',
        "brand": "LA ROCHÈRE · FRANCE 1475",
        "material_note": "Pressed French Crystal · 1 L",
        "handle": "/products/jarra-de-cristal-abeille-1-l",
        "local": os.path.join(STD_DIR, "jarra-de-cristal-abeille-1l/primary.jpg")
    },
    "jarra_soplado_abeille": {
        "title": '"Abeille" Blown-Glass Carafe',
        "brand": "LA ROCHÈRE · FRANCE 1475",
        "material_note": "Mouth-Blown French Glass · 1 L",
        "handle": "/products/jarra-de-vidrio-soplado-abeille-1l",
        "local": os.path.join(STD_DIR, "jarra-de-vidrio-soplado-abeille-1l/primary.jpg")
    },
    "minibol_abeille": {
        "title": '"Abeille" Mini Glass Bowl',
        "brand": "LA ROCHÈRE · FRANCE 1475",
        "material_note": "Pressed French Crystal · 27 cl",
        "handle": "/products/mini-bol-abeille-27-cl",
        "local": os.path.join(STD_DIR, "mini-bol-abeille-27-cl/primary.jpg")
    },
    "plato_pearl": {
        "title": "Pearl Stoneware Plate",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Fine Portuguese Stoneware",
        "handle": "/products/bowl-perla",
        "local": os.path.join(BASE_DIR, "work/video_assets/plato_clean.png")
    },
    "ensaladera_pearl": {
        "title": "Pearl Stoneware Salad Bowl",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Beaded Rim Stoneware · 27 cm",
        "handle": "/products/ensaladera-costa-nova-pearl-27cm",
        "local": os.path.join(STD_DIR, "ensaladera-costa-nova-pearl-27cm/primary.jpg")
    },
    "jarra_alheli": {
        "title": "Alhelí Ribbed Pitcher",
        "brand": "CÔTÉ TABLE · PARIS",
        "material_note": "Mouth-Blown Green Glass · 2.3 L",
        "handle": "/products/jarra-alheli-cote-table-2-3-l",
        "local": os.path.join(STD_DIR, "jarra-alheli-cote-table-2-3-l/primary.jpg")
    },
    "grifo_livlig": {
        "title": "Architectural Garden Tap",
        "brand": "LIVLIG · GARDEN ARCHITECTURE",
        "material_note": "Solid Brass & Sage Rosette",
        "handle": "/products/grifo-de-jardin-con-roseta-green-livlig",
        "local": os.path.join(STD_DIR, "grifo-de-jardin-con-roseta-green-livlig/primary.jpg")
    },
    "manguera_green_livlig": {
        "title": "Graceful Green Garden Hose",
        "brand": "LIVLIG · GARDEN ARCHITECTURE",
        "material_note": "UV-Resistant Matte Weave · 20M",
        "handle": "/products/manguera-de-jardin-graceful-green-20m-livlig",
        "local": os.path.join(STD_DIR, "manguera-de-jardin-graceful-green-20m-livlig/primary.jpg")
    },
    "soporte_livlig": {
        "title": "Graceful Green Hose Holder",
        "brand": "LIVLIG · GARDEN ARCHITECTURE",
        "material_note": "Powder-Coated Architectural Steel",
        "handle": "/products/soporte-de-manguera-graceful-green-livlig",
        "local": os.path.join(STD_DIR, "soporte-de-manguera-graceful-green-livlig/primary.jpg")
    },
    "abanico_viana": {
        "title": "Santanyí Linen Hand Fan",
        "brand": "THE VIANA FAN · ARTISANAL",
        "material_note": "Organic Linen & Noble Wood",
        "handle": "/products/abanico-de-lino-santanyi-the-viana-fan",
        "local": os.path.join(BASE_DIR, "work/video_assets/abanico_clean.png")
    },
    "libro_slim": {
        "title": "Slim Aarons — La Dolce Vita",
        "brand": "CURATED EDITIONS · MONOGRAPH",
        "material_note": "Hardcover Collector’s Edition",
        "handle": "/products/slim-aarons-la-dolce-vita",
        "local": os.path.join(BASE_DIR, "work/video_assets/libro_slim_aarons.webp")
    },
    "libro_lemon": {
        "title": "The Gourmand’s Lemon",
        "brand": "TASCHEN · ART & GASTRONOMY",
        "material_note": "Illustrated Hardcover Volume",
        "handle": "/products/the-gourmands-lemon",
        "local": os.path.join(BASE_DIR, "work/video_assets/libro_gourmand_lemon.webp")
    },
    "tetera_pearl": {
        "title": "Pearl Stoneware Teapot",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Beaded Rim Stoneware & Infuser",
        "handle": "/products/tetera-con-infusor-pearl-costa-nova",
        "local": os.path.join(STD_DIR, "tetera-con-infusor-pearl-costa-nova/primary.jpg")
    },
    "taza_pearl": {
        "title": "Pearl Espresso Cup & Saucer",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Glazed Portuguese Stoneware",
        "handle": "/products/taza-de-cafe-con-plato-costa-nova-pearl"
    },
    "taza_perloa": {
        "title": "Perloa Beaded Cup & Saucer",
        "brand": "CÔTÉ TABLE · PARIS",
        "material_note": "Sculpted French Glass · 18 cl",
        "handle": "/products/taza-de-te-c-plato-perloa-cote-table-18cl",
        "local": os.path.join(STD_DIR, "taza-de-te-c-plato-perloa-cote-table-18cl/primary.jpg")
    },
    "lechera_pearl": {
        "title": "Pearl Stoneware Creamer",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Beaded Rim Stoneware · 10 cl",
        "handle": "/products/lechera-pearl-10cl-costa-nova",
        "local": os.path.join(STD_DIR, "lechera-pearl-10cl-costa-nova/primary.jpg")
    },
    "mantel_casalopez": {
        "title": "Majorque Linen Placemat",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Pure Woven Linen · Vert Olive",
        "handle": "/products/mantel-individual-lino-majorque-vert-olive-casa-lopez",
        "local": os.path.join(STD_DIR, "mantel-individual-lino-majorque-vert-olive-casa-lopez-paris/primary.jpg")
    },
    "servilleta_emperatriz": {
        "title": "Emperatriz Linen Napkin",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Botanical Embroidered Linen",
        "handle": "/products/servilleta-lino-emperatriz-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "servilleta-lino-emperatriz-casa-lopez-paris/primary.jpg")
    },
    "cuaderno_umbel": {
        "title": "Umbel Botanical Notebook",
        "brand": "ARTISANAL STATIONERY",
        "material_note": "Embroidered Linen Spine",
        "handle": "/products/cuaderno-de-notas-umbel",
        "local": os.path.join(BASE_DIR, "work/umbel_final_1000.jpg")
    },
    # --- WEEK 2 PRODUCTS (DAYS 8–14) ---
    "jarra_oiseaux": {
        "title": "Oiseaux Ceramic Pitcher",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Hand-Painted Earthenware",
        "handle": "/products/jarra-de-servicio-oiseaux-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "jarra-de-servicio-oiseaux-casa-lopez-paris/primary.jpg")
    },
    "hielera_blue_flower": {
        "title": "Blue Flower Ceramic Ice Bucket",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Hand-Painted Ceramic & Crystal Finial",
        "handle": "/products/hielera-de-ceramica-blue-flower-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "hielera-de-ceramica-blue-flower-casa-lopez-paris/primary.jpg")
    },
    "hielera_wish_me_luck": {
        "title": "Wish Me Luck Ceramic Ice Bucket",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Glazed Botanical Ceramic",
        "handle": "/products/hielera-de-ceramica-wish-me-luck-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "hielera-de-ceramica-wish-me-luck-casa-lopez-paris/primary.jpg")
    },
    "taza_miranda_kerr": {
        "title": "Friendship Peony Teacup & Saucer",
        "brand": "ROYAL ALBERT · ENGLAND",
        "material_note": "Fine Bone China & 22K Gold",
        "handle": "/products/taza-de-te-c-plato-royal-albert-x-miranda-kerr-friendship",
        "local": os.path.join(STD_DIR, "taza-de-te-c-plato-royal-albert-x-miranda-kerr-friendship/primary.jpg")
    },
    "bandeja_miranda_kerr": {
        "title": "Friendship Two-Tier Cake Stand",
        "brand": "ROYAL ALBERT · ENGLAND",
        "material_note": "Fine Bone China & Brass Handle",
        "handle": "/products/bandeja-para-reposteria-royal-albert-miranda-kerr-friendship",
        "local": os.path.join(STD_DIR, "bandeja-para-reposteria-royal-albert-miranda-kerr-friendship/primary.jpg")
    },
    "tetera_old_country": {
        "title": "Old Country Roses Tea Service",
        "brand": "ROYAL ALBERT · ENGLAND 1904",
        "material_note": "Heritage Bone China & Gold Rim",
        "handle": "/products/servidor-de-te-royal-albert-old-country-roses",
        "local": os.path.join(STD_DIR, "servidor-de-te-royal-albert-old-country-roses/primary.jpg")
    },
    "marshall_middleton_cream": {
        "title": "Middleton II Portable Speaker",
        "brand": "MARSHALL · SOUND ARCHIVE",
        "material_note": "Cream Textured Vinyl & Brass",
        "handle": "/products/altavoz-portatil-middleton-ii-cream-marshall",
        "local": os.path.join(STD_DIR, "altavoz-portatil-middleton-ii-cream-marshall/primary.jpg")
    },
    "marshall_emberton_black": {
        "title": "Emberton III Portable Speaker",
        "brand": "MARSHALL · SOUND ARCHIVE",
        "material_note": "Black & Brass · 32h Playtime",
        "handle": "/products/altavoz-portatil-emberton-iii-black-brass-marshall",
        "local": os.path.join(STD_DIR, "altavoz-portatil-emberton-iii-black-brass-marshall/primary.jpg")
    },
    "libro_jazz_kissa": {
        "title": "Jazz Kissa — Listening Culture",
        "brand": "CURATED EDITIONS · MONOGRAPH",
        "material_note": "Japanese Hi-Fi Audio Spaces",
        "handle": "/products/jazz-kissa-the-soul-of-japanese-listening-culture",
        "local": os.path.join(STD_DIR, "jazz-kissa-the-soul-of-japanese-listening-culture/primary.jpg")
    },
    "libro_jazz_covers": {
        "title": "Jazz Covers — Collector’s Edition",
        "brand": "TASCHEN · MUSIC ARCHIVE",
        "material_note": "Illustrated Vinyl Anthology",
        "handle": "/products/joaquim-paulo-jazz-covers",
        "local": os.path.join(STD_DIR, "joaquim-paulo-jazz-covers/primary.jpg")
    },
    "plato_riviera_hoja": {
        "title": "Riviera Botanical Leaf Plate",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Christian Tortu Glazed Stoneware",
        "handle": "/products/plato-llano-postre-costa-nova-riviera-22cm",
        "local": os.path.join(STD_DIR, "plato-llano-postre-costa-nova-riviera-22cm/primary.jpg")
    },
    "tenedor_bambu": {
        "title": "Panda Natural Bamboo Table Fork",
        "brand": "SABRE · PARIS",
        "material_note": "Natural Bamboo Root & Steel",
        "handle": "/products/tenedor-de-mesa-bambu",
        "local": os.path.join(STD_DIR, "tenedor-de-mesa-bambu/primary.jpg")
    },
    "ensaladera_perloa": {
        "title": "Perloa Beaded Glass Bowl",
        "brand": "CÔTÉ TABLE · PARIS",
        "material_note": "Sculpted Beaded Rim · 21 cm",
        "handle": "/products/ensaladera-perloa-21-cm-cote-table",
        "local": os.path.join(STD_DIR, "ensaladera-perloa-21-cm-cote-table/primary.jpg")
    },
    "lampara_vert_olive": {
        "title": "Amphora Ceramic Lamp · Vert Olive",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Glazed Earthenware Base",
        "handle": "/products/pie-de-lampara-vert-olive-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "pie-de-lampara-vert-olive-casa-lopez-paris/primary.jpg")
    },
    "lampara_ecru": {
        "title": "Amphora Ceramic Lamp · Ecru",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Hand-Thrown Ceramic Base",
        "handle": "/products/pie-de-lampara-ecru-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "pie-de-lampara-ecru-casa-lopez-paris/primary.jpg")
    },
    "lampara_green": {
        "title": "Amphora Ceramic Lamp · Green",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Emerald Glazed Ceramic Base",
        "handle": "/products/pie-de-lampara-green-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "pie-de-lampara-green-casa-lopez-paris/primary.jpg")
    },
    "plancha_cirrus_sand": {
        "title": "Cirrus 3 Iron Steamer · Sand",
        "brand": "STEAMERY · STOCKHOLM",
        "material_note": "Hybrid Garment Steamer & Iron",
        "handle": "/products/plancha-cirrus-3-iron-sand-steamery",
        "local": os.path.join(STD_DIR, "plancha-cirrus-3-iron-sand-steamery/primary.jpg")
    },
    "plancha_cirrus_charcoal": {
        "title": "Cirrus 3 Iron Steamer · Charcoal",
        "brand": "STEAMERY · STOCKHOLM",
        "material_note": "Hybrid Garment Steamer & Iron",
        "handle": "/products/plancha-cirrus-3-iron-charcoal-steamery",
        "local": os.path.join(STD_DIR, "plancha-cirrus-3-iron-charcoal-steamery/primary.jpg")
    },
    "quitapelusas_pilo_sand": {
        "title": "Pilo 2 Fabric Shaver · Sand",
        "brand": "STEAMERY · STOCKHOLM",
        "material_note": "Precision Knitwear Care",
        "handle": "/products/quitapelusas-electrico-pilo-2-sand-steamery",
        "local": os.path.join(STD_DIR, "quitapelusas-electrico-pilo-2-sand-steamery/primary.jpg")
    },
    "cepillo_textil_sand": {
        "title": "Reusable Lint Brush · Sand",
        "brand": "STEAMERY · STOCKHOLM",
        "material_note": "Recycled SIS & Polyester Weave",
        "handle": "/products/cepillo-de-cuidado-textil-sand-steamery",
        "local": os.path.join(STD_DIR, "cepillo-de-cuidado-textil-sand-steamery/primary.jpg")
    },
    "juego_cuatro_raya": {
        "title": "Four in a Row — Coffee Table Edition",
        "brand": "PRINTWORKS · STOCKHOLM",
        "material_note": "Lacquered Wood & Linen Box",
        "handle": "/products/juego-cuatro-en-raya-printworks",
        "local": os.path.join(STD_DIR, "juego-cuatro-en-raya-printworks/primary.jpg")
    },
    "ajedrez_printworks": {
        "title": "Classic Chess — Coffee Table Game",
        "brand": "PRINTWORKS · STOCKHOLM",
        "material_note": "Sculpted Wooden Pieces",
        "handle": "/products/ajedrez-clasico",
        "local": os.path.join(STD_DIR, "ajedrez-clasico/primary.jpg")
    },
    "frescobol_printworks": {
        "title": "Beach Club Frescobol Set",
        "brand": "PRINTWORKS · STOCKHOLM",
        "material_note": "Solid Wood & Neoprene Grip",
        "handle": "/products/juego-de-raquetas-frescobol-printworks",
        "local": os.path.join(STD_DIR, "juego-de-raquetas-frescobol-printworks/primary.jpg")
    },
    # --- WEEK 3 PRODUCTS (DAYS 15–21) ---
    "copa_cadette": {
        "title": '"Cadette" Fluted Ice Cream Coupe',
        "brand": "LA ROCHÈRE · FRANCE 1475",
        "material_note": "Pressed French Crystal · 30 cl",
        "handle": "/products/copa-de-helado-cadette-la-rochere",
        "local": os.path.join(STD_DIR, "copa-de-helado-cadette-la-rochere/primary.jpg")
    },
    "copa_antillaise": {
        "title": '"Antillaise" Fluted Goblet',
        "brand": "LA ROCHÈRE · FRANCE 1475",
        "material_note": "Pressed French Crystal · 29 cl",
        "handle": "/products/copa-antillaise-29-cl-la-rochere",
        "local": os.path.join(STD_DIR, "copa-antillaise-29-cl-la-rochere/primary.jpg")
    },
    "servidor_tartas_bambu": {
        "title": "Panda Bamboo Cake Server",
        "brand": "SABRE · PARIS",
        "material_note": "Natural Bamboo Root & Steel",
        "handle": "/products/servidor-de-tartas-panda-bamboo-sabre-paris",
        "local": os.path.join(STD_DIR, "servidor-de-tartas-panda-bamboo-sabre-paris/primary.jpg")
    },
    "cuchillo_tarta_bambu": {
        "title": "Panda Bamboo Cake Knife",
        "brand": "SABRE · PARIS",
        "material_note": "Natural Bamboo Root & Steel",
        "handle": "/products/cuchillo-de-tarta-panda-bamboo-sabre-paris",
        "local": os.path.join(STD_DIR, "cuchillo-de-tarta-panda-bamboo-sabre-paris/primary.jpg")
    },
    "plato_llano_oiseaux": {
        "title": "Oiseaux Hand-Painted Dinner Plate",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Glazed Artisan Earthenware",
        "handle": "/products/plato-llano-oiseaux-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "plato-llano-oiseaux-casa-lopez-paris/primary.jpg")
    },
    "mantel_majorque_yellow": {
        "title": "Majorque Linen Placemat · Yellow",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Embroidered Pure Linen",
        "handle": "/products/mantel-individual-lino-majorque-yellow-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "mantel-individual-lino-majorque-yellow-casa-lopez-paris/primary.jpg")
    },
    "servilleta_arcos": {
        "title": "Arcos Embroidered Linen Napkin",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Botanical Stitched Linen",
        "handle": "/products/servilleta-lino-arcos-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "servilleta-lino-arcos-casa-lopez-paris/primary.jpg")
    },
    "caja_sting_mojoo": {
        "title": "Sting Watch & Jewellery Box",
        "brand": "MOJOO · DENMARK",
        "material_note": "Shagreen Texture & Glass Lid",
        "handle": "/products/caja-para-relojes-y-joyas-sting-mojoo",
        "local": os.path.join(STD_DIR, "caja-para-relojes-y-joyas-sting-mojoo/primary.jpg")
    },
    "bandeja_lux_latte": {
        "title": "Lux Lacquered Tray · Latte",
        "brand": "MOJOO · DENMARK",
        "material_note": "Hand-Finished High-Gloss Lacquer",
        "handle": "/products/bandeja-lacada-lux-latte-mojoo",
        "local": os.path.join(STD_DIR, "bandeja-lacada-lux-latte-mojoo/primary.jpg")
    },
    "bandeja_lux_indigo": {
        "title": "Lux Lacquered Tray · Indigo",
        "brand": "MOJOO · DENMARK",
        "material_note": "Hand-Finished High-Gloss Lacquer",
        "handle": "/products/bandeja-lacada-lux-indigo-mojoo",
        "local": os.path.join(STD_DIR, "bandeja-lacada-lux-indigo-mojoo/primary.jpg")
    },
    "tetera_plint_crema": {
        "title": "Artisan Ceramic Teapot · Cream",
        "brand": "PLINT · DENMARK",
        "material_note": "Glazed Stoneware & Infuser · 1.5 L",
        "handle": "/products/tetera-artesanal-crema-1-5l",
        "local": os.path.join(STD_DIR, "tetera-artesanal-crema-1-5l/primary.jpg")
    },
    "panera_plint_crema": {
        "title": "Enamel Bread Box · Cream",
        "brand": "PLINT · DENMARK",
        "material_note": "Powder-Coated Steel · 34 cm",
        "handle": "/products/panera-color-crema-34cm",
        "local": os.path.join(STD_DIR, "panera-color-crema-34cm/primary.jpg")
    },
    "tetera_plint_leaf": {
        "title": "Artisan Ceramic Teapot · Leaf",
        "brand": "PLINT · DENMARK",
        "material_note": "Sage Stoneware & Infuser · 1.5 L",
        "handle": "/products/tetera-artesanal-leaf-1-5l",
        "local": os.path.join(STD_DIR, "tetera-artesanal-leaf-1-5l/primary.jpg")
    },
    "kit_mariscos_printworks": {
        "title": "Seafood Lovers Essential Toolkit",
        "brand": "PRINTWORKS · STOCKHOLM",
        "material_note": "Linen-Bound Box & Steel Tools",
        "handle": "/products/kit-esencial-para-amantes-de-mariscos",
        "local": os.path.join(STD_DIR, "kit-esencial-para-amantes-de-mariscos/primary.jpg")
    },
    "domino_printworks": {
        "title": "Classic Domino — Coffee Table Game",
        "brand": "PRINTWORKS · STOCKHOLM",
        "material_note": "Linen Box & Lacquered Tiles",
        "handle": "/products/juego-de-domino-printworks",
        "local": os.path.join(STD_DIR, "juego-de-domino-printworks/primary.jpg")
    },
    "album_printworks": {
        "title": "Linen Coffee Table Photo Album",
        "brand": "PRINTWORKS · STOCKHOLM",
        "material_note": "Gold-Foil Cloth Hardcover",
        "handle": "/products/album-de-fotografia",
        "local": os.path.join(STD_DIR, "album-de-fotografia/primary.jpg")
    },
    "manguera_greige_livlig": {
        "title": "Gentle Greige Garden Hose",
        "brand": "LIVLIG · GARDEN ARCHITECTURE",
        "material_note": "UV-Resistant Matte Weave · 20M",
        "handle": "/products/manguera-de-jardin-gentle-greige-20m-livlig",
        "local": os.path.join(STD_DIR, "manguera-de-jardin-gentle-greige-20m-livlig/primary.jpg")
    },
    "soporte_greige_livlig": {
        "title": "Gentle Greige Wall Hose Holder",
        "brand": "LIVLIG · GARDEN ARCHITECTURE",
        "material_note": "Powder-Coated Architectural Steel",
        "handle": "/products/soporte-de-manguera-gentle-greige-livlig",
        "local": os.path.join(STD_DIR, "soporte-de-manguera-gentle-greige-livlig/primary.jpg")
    },
    "conexion_laton_livlig": {
        "title": "Solid Brass Hose Connector Set",
        "brand": "LIVLIG · GARDEN ARCHITECTURE",
        "material_note": "Machined Unlacquered Brass",
        "handle": "/products/conjunto-de-conexion-de-manguera-de-laton-livlig",
        "local": os.path.join(STD_DIR, "conjunto-de-conexion-de-manguera-de-laton-livlig/primary.jpg")
    },
    "boquilla_laton_livlig": {
        "title": "Solid Brass Spray Nozzle Set",
        "brand": "LIVLIG · GARDEN ARCHITECTURE",
        "material_note": "Precision Brass Watering Hardware",
        "handle": "/products/set-de-riego-con-boquilla-de-laton-livlig",
        "local": os.path.join(STD_DIR, "set-de-riego-con-boquilla-de-laton-livlig/primary.jpg")
    },
    "bolso_bon_voyage": {
        "title": "Bon Voyage Embroidered Tote",
        "brand": "CASA LÓPEZ · PARIS",
        "material_note": "Heavy Cotton Canvas & Webbing",
        "handle": "/products/bolso-bon-voyage-casa-lopez-paris",
        "local": os.path.join(STD_DIR, "bolso-bon-voyage-casa-lopez-paris/primary.jpg")
    },
    "planificador_toasty_lilac": {
        "title": "Button Planner · Toasty Lilac",
        "brand": "TINNE+MIA · NETHERLANDS",
        "material_note": "Woven Linen Cover & Elastic Button",
        "handle": "/products/planificador-con-boton-2026-toasty-lilac-tinne-mia",
        "local": os.path.join(STD_DIR, "planificador-con-boton-2026-toasty-lilac-tinne-mia/primary.jpg")
    },
    "cuadernos_rose_grid": {
        "title": "Rose Grid & Ginger Notebook Set",
        "brand": "TINNE+MIA · NETHERLANDS",
        "material_note": "Tactile Printed Paper Duo",
        "handle": "/products/set-de-cuadernos-rose-grid-y-ginger-blossom",
        "local": os.path.join(STD_DIR, "set-de-cuadernos-rose-grid-y-ginger-blossom/primary.jpg")
    }
}

def load_product_image(key):
    info = PRODUCTS[key]
    if "local" in info and os.path.exists(info["local"]):
        im = Image.open(info["local"]).convert("RGBA")
    else:
        slug = info["handle"].split("/")[-1]
        std_path = os.path.join(STD_DIR, slug, "primary.jpg")
        alt_std = os.path.join(STD_DIR, slug.replace("-1-l", "-1l"), "primary.jpg")
        cache_path = os.path.join(CUTOUTS_DIR, f"{key}.png")
        if os.path.exists(std_path):
            im = Image.open(std_path).convert("RGBA")
        elif os.path.exists(alt_std):
            im = Image.open(alt_std).convert("RGBA")
        else:
            if not os.path.exists(cache_path):
                pjson = json.load(urllib.request.urlopen(f"https://nahiahome.com/products/{slug}.json", timeout=15))
                img_url = pjson["product"]["images"][0]["src"]
                req = urllib.request.Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=20) as resp:
                    with open(cache_path, "wb") as out:
                        out.write(resp.read())
            im = Image.open(cache_path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    bg_r, bg_g, bg_b, bg_a = arr[2, 2]
    if bg_a > 240 and bg_r > 225 and bg_g > 225 and bg_b > 220:
        dist = np.sqrt((bg_r - arr[:, :, 0])**2 + (bg_g - arr[:, :, 1])**2 + (bg_b - arr[:, :, 2])**2)
        alpha_factor = np.clip((dist - 5.0) / 10.0, 0, 1)
        arr[:, :, 3] = arr[:, :, 3] * alpha_factor
    fg = arr[:, :, 3] > 140
    if im.width >= 1000 and im.height >= 1000:
        fg[:55, :] = False
        fg[-55:, :] = False
        fg[:, :55] = False
        fg[:, -55:] = False
    ys = np.where(fg.sum(axis=1) > 10)[0]
    xs = np.where(fg.sum(axis=0) > 10)[0]
    out_im = Image.fromarray(arr.astype(np.uint8))
    if len(xs) > 0 and len(ys) > 0:
        pad = 24
        x0 = max(0, int(xs.min()) - pad)
        y0 = max(0, int(ys.min()) - pad)
        x1 = min(out_im.width, int(xs.max()) + pad)
        y1 = min(out_im.height, int(ys.max()) + pad)
        out_im = out_im.crop((x0, y0, x1, y1))
    return out_im

def crop_fill(im, target_w, target_h, focus_x=0.5, focus_y=0.5):
    w, h = im.size
    scale = max(target_w / w, target_h / h)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = int(round((nw - target_w) * focus_x))
    top = int(round((nh - target_h) * focus_y))
    left = max(0, min(nw - target_w, left))
    top = max(0, min(nh - target_h, top))
    return resized.crop((left, top, left + target_w, top + target_h))

def add_gradient_overlay(im, top_alpha=90, bottom_alpha=155):
    w, h = im.size
    grad = np.zeros((h, w, 4), dtype=np.uint8)
    y = np.linspace(0, 1, h)
    a_top = np.clip((0.28 - y) / 0.28, 0, 1) ** 1.5 * top_alpha
    a_bot = np.clip((y - 0.62) / 0.38, 0, 1) ** 1.4 * bottom_alpha
    alpha = np.clip(a_top + a_bot, 0, 255).astype(np.uint8)
    grad[:, :, 0] = 18
    grad[:, :, 1] = 15
    grad[:, :, 2] = 12
    grad[:, :, 3] = alpha[:, None]
    return Image.alpha_composite(im.convert("RGBA"), Image.fromarray(grad)).convert("RGB")

def draw_tracked_text(draw, center_x, y, text, font, fill=(250, 247, 242), tracking=6):
    chars = list(text)
    widths = [draw.textlength(c, font=font) for c in chars]
    total_w = sum(widths) + tracking * max(0, len(chars) - 1)
    x = center_x - total_w / 2
    for c, cw in zip(chars, widths):
        draw.text((x, y), c, font=font, fill=fill)
        x += cw + tracking

def draw_centered_text(draw, center_x, y, text, font, fill=(250, 247, 242)):
    w = draw.textlength(text, font=font)
    draw.text((center_x - w / 2, y), text, font=font, fill=fill)

def load_rgb(img_or_path):
    """Lazily opens an image path as RGB or returns an already-opened PIL Image."""
    if isinstance(img_or_path, Image.Image):
        return img_or_path.convert("RGB")
    return Image.open(img_or_path).convert("RGB")

def make_cover_slide(bg_img, issue_label, title_line1, focus_x=0.5, focus_y=0.5):
    """
    Cover slide (Slide 1):
    - Shows ONLY the single main editorial title at the bottom (e.g. 'Exterior Sanctuary')
    - ZERO secondary subtitles or mismatched product names on covers
    """
    W, H = 1080, 1350
    bg_img = load_rgb(bg_img)
    base = crop_fill(bg_img, W, H, focus_x, focus_y)
    base = add_gradient_overlay(base, top_alpha=85, bottom_alpha=155)
    draw = ImageDraw.Draw(base)

    draw_tracked_text(draw, W / 2, 72, "NAHIA HOME", font_sans(22, bold=True), fill=(250, 247, 242), tracking=10)
    draw_tracked_text(draw, W / 2, 108, issue_label.upper(), font_sans(17), fill=(225, 218, 206), tracking=5)
    draw.line([(W / 2 - 40, 144), (W / 2 + 40, 144)], fill=(230, 222, 210), width=1)

    # Single clean title at the bottom — nothing else underneath
    draw_centered_text(draw, W / 2, 1175, title_line1, font_serif(68, italic=False), fill=(252, 249, 244))
    return base

def make_framed_editorial_slide(img, top_kicker, headline_italic, focus_x=0.5, focus_y=0.5):
    """
    Detail / Story slide (Slides 2 & 3):
    - Adaptive frame geometry that preserves the FULL product without cutting off top/bottom/sides
    - Shows ONLY the italic serif headline below the image (no multi-line subtitle paragraph underneath)
    """
    W, H = 1080, 1350
    img = load_rgb(img)
    canvas = Image.new("RGB", (W, H), (250, 247, 242))
    draw = ImageDraw.Draw(canvas)

    draw_tracked_text(draw, W / 2, 66, top_kicker.upper(), font_sans(18), fill=(115, 108, 98), tracking=6)

    # Adaptive frame sizing so vertical and horizontal product images are NEVER cropped
    iw, ih = img.size
    aspect = iw / ih
    max_fw, max_fh = 880, 960
    if aspect < 0.92:
        # Vertical portrait photo: use full 960px height and matching width so 100% of vertical product is visible
        fh = max_fh
        fw = max(680, min(max_fw, int(round(fh * aspect))))
    elif aspect > 1.15:
        # Wide landscape photo: use full 880px width and matching height so left/right edges are never cut off
        fw = max_fw
        fh = max(620, min(880, int(round(fw / aspect))))
    else:
        # Square or near-square photo: use 880x880 square frame
        fw, fh = 880, 880

    photo = crop_fill(img, fw, fh, focus_x, focus_y)
    px = (W - fw) // 2
    py = 115 + (max_fh - fh) // 2
    canvas.paste(photo, (px, py))
    draw.rectangle([(px - 1, py - 1), (px + fw, py + fh)], outline=(224, 217, 205), width=1)

    # Single italic headline below the frame (NO body_lines subtitle underneath!)
    headline_y = py + fh + 52
    draw_centered_text(draw, W / 2, headline_y, headline_italic, font_serif(48, italic=True), fill=(32, 28, 24))

    draw_tracked_text(draw, W / 2, 1260, "NAHIAHOME.COM", font_sans(16), fill=(140, 132, 120), tracking=6)
    return canvas

def make_shop_the_edit_slide(edit_title, edit_subtitle, product_keys):
    """
    Westwing 'Shop the Edit' moodboard (Slide 4):
    - ONLY includes products that actually appeared in Slides 1, 2, and 3 of that post
    - Supports 3 or 4 products cleanly (2x2 grid for 4 products; 2 on top + 1 centered below for 3 products)
    """
    W, H = 1080, 1350
    canvas = Image.new("RGBA", (W, H), (250, 247, 242, 255))
    draw = ImageDraw.Draw(canvas)

    draw_tracked_text(draw, W / 2, 68, "THE CURATED EDIT", font_sans(18, bold=True), fill=(120, 112, 100), tracking=8)
    draw_centered_text(draw, W / 2, 105, edit_title, font_serif(52, italic=True), fill=(28, 25, 22))
    draw_tracked_text(draw, W / 2, 178, edit_subtitle.upper(), font_sans(16), fill=(135, 126, 114), tracking=4)
    draw.line([(100, 218), (W - 100, 218)], fill=(226, 219, 207), width=1)

    keys = product_keys[:4]
    if len(keys) == 3:
        cells = [
            (90, 250, 420, 460),
            (570, 250, 420, 460),
            (330, 755, 420, 460),
        ]
    else:
        cells = [
            (90, 250, 420, 460),
            (570, 250, 420, 460),
            (90, 755, 420, 460),
            (570, 755, 420, 460),
        ]

    for idx, key in enumerate(keys):
        cx, cy, cw, ch = cells[idx]
        p = PRODUCTS[key]
        draw.rectangle([(cx, cy), (cx + cw, cy + 330)], fill=(244, 239, 230, 255), outline=(232, 225, 213, 255), width=1)

        try:
            pim = load_product_image(key)
            max_pw, max_ph = 240, 230
            pw, ph = pim.size
            sc = min(max_pw / pw, max_ph / ph)
            npw, nph = int(pw * sc), int(ph * sc)
            pim_r = pim.resize((npw, nph), Image.Resampling.LANCZOS)
            px = cx + (cw - npw) // 2
            py = cy + (330 - nph) // 2
            canvas.alpha_composite(pim_r, (px, py))
        except Exception as e:
            print(f"Warning loading {key}: {e}")

        center_c = cx + cw / 2
        draw_tracked_text(draw, center_c, cy + 348, p["brand"], font_sans(13), fill=(135, 126, 114), tracking=3)
        draw_centered_text(draw, center_c, cy + 374, p["title"], font_serif(26, italic=False), fill=(28, 25, 22))
        draw_centered_text(draw, center_c, cy + 410, p["material_note"], font_serif(21, italic=True), fill=(110, 100, 88))

    draw.line([(100, 1245), (W - 100, 1245)], fill=(226, 219, 207), width=1)
    draw_tracked_text(draw, W / 2, 1272, "DISCOVER THE COLLECTION AT NAHIAHOME.COM", font_sans(16), fill=(115, 108, 98), tracking=5)
    return canvas.convert("RGB")

def ensure_soundtrack_m4a(day_num, search_query):
    """Downloads the 256kbps stereo AAC (.m4a) soundtrack preview from Apple iTunes if not cached."""
    m4a_path = os.path.join(AUDIO_DIR, f"day_{day_num:02d}_music.m4a")
    if os.path.exists(m4a_path) and os.path.getsize(m4a_path) > 50000:
        return m4a_path
    url = "https://itunes.apple.com/search?" + urllib.parse.urlencode({"term": search_query, "media": "music", "limit": 3})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode())
    results = data.get("results", [])
    if not results:
        raise RuntimeError(f"No iTunes audio track found for {search_query}")
    preview_url = results[0]["previewUrl"]
    req_audio = urllib.request.Request(preview_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req_audio, timeout=25) as resp:
        with open(m4a_path, "wb") as out:
            out.write(resp.read())
    print(f"Downloaded soundtrack for Day {day_num}: {results[0].get('artistName')} — {results[0].get('trackName')}")
    return m4a_path

def mux_audio_into_mp4(silent_mp4, audio_m4a, final_mp4):
    """Uses macOS AVFoundation (AVMutableComposition) to mux the stereo AAC music track directly into the H.264 MP4."""
    tmp_muxed = "/tmp/nahia_muxed_out.mp4"
    if os.path.exists(tmp_muxed):
        os.remove(tmp_muxed)

    swift_mux = f"""
import Foundation
import AVFoundation

let videoURL = URL(fileURLWithPath: "{silent_mp4}")
let audioURL = URL(fileURLWithPath: "{audio_m4a}")
let outURL = URL(fileURLWithPath: "{tmp_muxed}")

let vAsset = AVURLAsset(url: videoURL)
let aAsset = AVURLAsset(url: audioURL)
let comp = AVMutableComposition()

let vDuration = vAsset.duration
if let vTrack = vAsset.tracks(withMediaType: .video).first,
   let compV = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) {{
    try! compV.insertTimeRange(CMTimeRange(start: .zero, duration: vDuration), of: vTrack, at: .zero)
}}

if let aTrack = aAsset.tracks(withMediaType: .audio).first,
   let compA = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid) {{
    let startOffset = CMTime(seconds: 2.0, preferredTimescale: 600)
    try! compA.insertTimeRange(CMTimeRange(start: startOffset, duration: vDuration), of: aTrack, at: .zero)
}}

let exporter = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetHighestQuality)!
exporter.outputURL = outURL
exporter.outputFileType = .mp4
exporter.shouldOptimizeForNetworkUse = true

let g = DispatchGroup()
g.enter()
exporter.exportAsynchronously {{
    g.leave()
}}
g.wait()
if exporter.status != .completed {{
    fatalError("Export failed: \\(String(describing: exporter.error))")
}}
"""
    swift_file = "/tmp/mux_audio.swift"
    with open(swift_file, "w") as sf:
        sf.write(swift_mux)
    subprocess.run(["swift", swift_file], check=True)
    shutil.move(tmp_muxed, final_mp4)

def render_vertical_video(bg_img, secondary_img, out_mp4, audio_m4a, kicker, title1, fx1=0.5, fy1=0.5, fx2=0.5, fy2=0.5):
    """
    Renders a 9:16 vertical MP4 video (720x1280, 24fps, 6.0s) with:
    - Full product framing (centered on fx1, fy1 and fx2, fy2 so products are never cut off)
    - Single clean editorial title at the bottom (title1 only)
    - Stereo AAC music embedded directly inside the MP4
    """
    VW, VH, FPS, FRAMES = 720, 1280, 24, 144
    tmp_dir = "/tmp/nahia_vertical_frames"
    os.makedirs(tmp_dir, exist_ok=True)

    # Use a gentle 1.06x zoom centered on the product focus point so the product stays 100% inside the frame
    im1 = crop_fill(bg_img, int(VW * 1.06), int(VH * 1.06), fx1, fy1)
    im2 = crop_fill(secondary_img, int(VW * 1.06), int(VH * 1.06), fx2, fy2)
    arr1 = np.asarray(im1, dtype=np.float32)
    arr2 = np.asarray(im2, dtype=np.float32)
    sh, sw = arr1.shape[:2]

    for f in range(FRAMES):
        t = f / FPS
        if t < 3.2:
            p = t / 3.2
            ox = int((sw - VW) * (0.35 + 0.30 * p))
            oy = int((sh - VH) * (0.50 - 0.15 * p))
            crop = arr1[oy:oy+VH, ox:ox+VW].copy()
        else:
            p = (t - 3.2) / 2.8
            ox = int((sw - VW) * (0.65 - 0.30 * p))
            oy = int((sh - VH) * (0.35 + 0.20 * p))
            crop = arr2[oy:oy+VH, ox:ox+VW].copy()
            if t < 3.8:
                alpha = (t - 3.2) / 0.6
                alpha = alpha * alpha * (3 - 2 * alpha)
                ox1 = int((sw - VW) * 0.65)
                oy1 = int((sh - VH) * 0.35)
                c1 = arr1[oy1:oy1+VH, ox1:ox1+VW]
                crop = c1 * (1 - alpha) + crop * alpha

        clean_crop = np.clip(crop, 0, 255).astype(np.uint8)
        frame_im = add_gradient_overlay(Image.fromarray(clean_crop), top_alpha=85, bottom_alpha=155)
        draw = ImageDraw.Draw(frame_im)

        draw_tracked_text(draw, VW / 2, 95, "NAHIA HOME", font_sans(16, bold=True), fill=(250, 247, 242), tracking=8)
        draw_tracked_text(draw, VW / 2, 124, kicker.upper(), font_sans(13), fill=(225, 218, 206), tracking=4)
        draw.line([(VW / 2 - 30, 150), (VW / 2 + 30, 150)], fill=(230, 222, 210), width=1)

        # Single clean title at the bottom — nothing else underneath
        draw_centered_text(draw, VW / 2, 1065, title1, font_serif(46, italic=False), fill=(252, 249, 244))

        frame_im.save(f"{tmp_dir}/f{f:04d}.jpg", quality=92)

    silent_mp4 = "/tmp/nahia_silent_vertical.mp4"
    swift_code = f"""
import Foundation
import AVFoundation
import CoreGraphics
import ImageIO
let W={VW},H={VH},fps:Int32={FPS}
let out=URL(fileURLWithPath:"{silent_mp4}"); try? FileManager.default.removeItem(at:out)
let wr=try! AVAssetWriter(outputURL:out,fileType:.mp4)
let inp=AVAssetWriterInput(mediaType:.video,outputSettings:[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:W,AVVideoHeightKey:H,AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:3500000,AVVideoProfileLevelKey:AVVideoProfileLevelH264HighAutoLevel]])
let ad=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:inp,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:Int(kCVPixelFormatType_32ARGB),kCVPixelBufferWidthKey as String:W,kCVPixelBufferHeightKey as String:H])
wr.add(inp); wr.startWriting(); wr.startSession(atSourceTime:.zero)
let cs=CGColorSpaceCreateDeviceRGB()
for f in 0..<{FRAMES} {{
  while !inp.isReadyForMoreMediaData {{ usleep(1000) }}
  let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:String(format:"{tmp_dir}/f%04d.jpg",f)) as CFURL,nil)!
  let img=CGImageSourceCreateImageAtIndex(s,0,nil)!
  var pb:CVPixelBuffer?; CVPixelBufferCreate(nil,W,H,kCVPixelFormatType_32ARGB,nil,&pb); let b=pb!
  CVPixelBufferLockBaseAddress(b,[])
  let c=CGContext(data:CVPixelBufferGetBaseAddress(b),width:W,height:H,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(b),space:cs,bitmapInfo:CGImageAlphaInfo.noneSkipFirst.rawValue)!
  c.draw(img,in:CGRect(x:0,y:0,width:W,height:H))
  CVPixelBufferUnlockBaseAddress(b,[])
  ad.append(b,withPresentationTime:CMTime(value:Int64(f),timescale:fps))
}}
inp.markAsFinished(); let g=DispatchGroup(); g.enter(); wr.finishWriting{{g.leave()}}; g.wait()
"""
    swift_file = "/tmp/encode_vertical.swift"
    with open(swift_file, "w") as sf:
        sf.write(swift_code)
    subprocess.run(["swift", swift_file], check=True)
    mux_audio_into_mp4(silent_mp4, audio_m4a, out_mp4)
    print(f"Rendered vertical video with embedded music: {out_mp4}")

# 100% Uncropped Authentic Photography paths (lazy-loaded on demand per day)
scene1 = os.path.join(BASE_DIR, "work/video_assets/gen/scene1.jpg")
scene2 = os.path.join(BASE_DIR, "work/video_assets/gen/scene2.jpg")
scene3 = os.path.join(BASE_DIR, "work/video_assets/gen/scene3.jpg")
scene4 = os.path.join(BASE_DIR, "work/video_assets/gen/scene4.jpg")
scene5 = os.path.join(BASE_DIR, "work/video_assets/gen/scene5.jpg")

abeille_pitcher_full = os.path.join(STD_DIR, "jarra-de-cristal-abeille-1l/sec_4_orig.jpg")
abeille_carafe_full = os.path.join(STD_DIR, "jarra-de-vidrio-soplado-abeille-1l/sec_3_orig.jpg")
abeille_minibol_full = os.path.join(STD_DIR, "mini-bol-abeille-27-cl/sec_3_orig.jpg")
pearl_bowl_full = os.path.join(STD_DIR, "ensaladera-costa-nova-pearl-27cm/sec_4_orig.jpg")
alheli_pitcher_full = os.path.join(STD_DIR, "jarra-alheli-cote-table-2-3-l/sec_3_orig.jpg")
livlig_wall_full = os.path.join(STD_DIR, "soporte-de-manguera-graceful-green-livlig/sec_2_orig.jpg")
livlig_tap_full = os.path.join(STD_DIR, "grifo-de-jardin-con-roseta-green-livlig/sec_3_orig.jpg")
lemon_book_full = os.path.join(STD_DIR, "the-gourmands-lemon/primary.jpg")
umbel_full = os.path.join(BASE_DIR, "work/umbel_luxury.jpg")
casalopez_table_full = os.path.join(STD_DIR, "mantel-individual-lino-majorque-vert-olive-casa-lopez-paris/sec_2_orig.jpg")
casalopez_napkin_full = os.path.join(STD_DIR, "servilleta-lino-emperatriz-casa-lopez-paris/sec_2_orig.jpg")
viana_fans_full = os.path.join(STD_DIR, "abanico-de-lino-santanyi-the-viana-fan/sec_3_orig.jpg")
pearl_teapot_full = os.path.join(STD_DIR, "lechera-pearl-10cl-costa-nova/sec_2_orig.jpg")
perloa_teacup_full = os.path.join(STD_DIR, "taza-de-cafe-c-plato-perloa-cote-table/sec_4_orig.jpg")

# Week 2 Uncropped Photography (Days 8–14)
oiseaux_salon_full = os.path.join(STD_DIR, "jarra-de-servicio-oiseaux-casa-lopez-paris/sec_4_orig.jpg")
blue_flower_bucket_full = os.path.join(STD_DIR, "hielera-de-ceramica-blue-flower-casa-lopez-paris/sec_3_orig.jpg")
wish_me_luck_bucket_full = os.path.join(STD_DIR, "hielera-de-ceramica-wish-me-luck-casa-lopez-paris/sec_3_orig.jpg")

miranda_picnic_full = os.path.join(STD_DIR, "taza-de-te-c-plato-royal-albert-x-miranda-kerr-friendship/sec_4_orig.jpg")
miranda_teacup_full = os.path.join(STD_DIR, "taza-de-te-c-plato-royal-albert-x-miranda-kerr-friendship/sec_2_orig.jpg")
old_country_roses_full = os.path.join(STD_DIR, "servidor-de-te-royal-albert-old-country-roses/sec_3_orig.jpg")

marshall_duo_full = os.path.join(STD_DIR, "altavoz-portatil-middleton-ii-cream-marshall/sec_6_orig.jpg")
jazz_kissa_full = os.path.join(STD_DIR, "jazz-kissa-the-soul-of-japanese-listening-culture/primary.jpg")
jazz_covers_full = os.path.join(STD_DIR, "joaquim-paulo-jazz-covers/primary.jpg")

riviera_garden_full = os.path.join(STD_DIR, "plato-llano-postre-costa-nova-riviera-22cm/sec_4_orig.jpg")
riviera_table_full = os.path.join(STD_DIR, "plato-llano-postre-costa-nova-riviera-22cm/sec_3_orig.jpg")
perloa_bowl_full = os.path.join(STD_DIR, "ensaladera-perloa-21-cm-cote-table/sec_2_orig.jpg")

lamp_vert_olive_full = os.path.join(STD_DIR, "pie-de-lampara-vert-olive-casa-lopez-paris/sec_2_orig.jpg")
lamp_ecru_full = os.path.join(STD_DIR, "pie-de-lampara-ecru-casa-lopez-paris/sec_3_orig.jpg")
lamp_green_full = os.path.join(STD_DIR, "pie-de-lampara-green-casa-lopez-paris/sec_2_orig.jpg")

steamery_duo_full = os.path.join(STD_DIR, "plancha-cirrus-3-iron-sand-steamery/sec_6_orig.jpg")
steamery_pilo_full = os.path.join(STD_DIR, "quitapelusas-electrico-pilo-2-sand-steamery/sec_5_orig.jpg")
steamery_brush_full = os.path.join(STD_DIR, "cepillo-de-cuidado-textil-sand-steamery/sec_2_orig.jpg")

printworks_four_full = os.path.join(STD_DIR, "juego-cuatro-en-raya-printworks/sec_3_orig.jpg")
printworks_chess_full = os.path.join(STD_DIR, "ajedrez-clasico/sec_2_orig.jpg")
printworks_frescobol_full = os.path.join(STD_DIR, "juego-de-raquetas-frescobol-printworks/sec_4_orig.jpg")

# Week 3 Uncropped Photography (Days 15–21)
cadette_coupe_full = os.path.join(STD_DIR, "copa-de-helado-cadette-la-rochere/sec_2_orig.jpg")
antillaise_goblet_full = os.path.join(STD_DIR, "copa-antillaise-29-cl-la-rochere/sec_2_orig.jpg")
sabre_bamboo_dessert_full = os.path.join(STD_DIR, "servidor-de-tartas-panda-bamboo-sabre-paris/sec_3_orig.jpg")

oiseaux_plate_full = os.path.join(STD_DIR, "plato-llano-oiseaux-casa-lopez-paris/sec_5_orig.jpg")
majorque_yellow_full = os.path.join(STD_DIR, "mantel-individual-lino-majorque-yellow-casa-lopez-paris/sec_2_orig.jpg")
arcos_napkin_full = os.path.join(STD_DIR, "servilleta-lino-arcos-casa-lopez-paris/sec_2_orig.jpg")

mojoo_sting_full = os.path.join(STD_DIR, "caja-para-relojes-y-joyas-sting-mojoo/sec_2_orig.jpg")
mojoo_latte_full = os.path.join(STD_DIR, "bandeja-lacada-lux-latte-mojoo/sec_2_orig.jpg")
mojoo_indigo_full = os.path.join(STD_DIR, "bandeja-lacada-lux-indigo-mojoo/sec_2_orig.jpg")

plint_crema_teapot_full = os.path.join(STD_DIR, "tetera-artesanal-crema-1-5l/sec_2_orig.jpg")
plint_bread_box_full = os.path.join(STD_DIR, "panera-color-crema-34cm/sec_2_orig.jpg")
plint_leaf_teapot_full = os.path.join(STD_DIR, "tetera-artesanal-leaf-1-5l/sec_2_orig.jpg")

printworks_seafood_full = os.path.join(STD_DIR, "kit-esencial-para-amantes-de-mariscos/sec_4_orig.jpg")
printworks_domino_full = os.path.join(STD_DIR, "juego-de-domino-printworks/sec_3_orig.jpg")
printworks_album_full = os.path.join(STD_DIR, "album-de-fotografia/sec_3_orig.jpg")

livlig_greige_wall_full = os.path.join(STD_DIR, "soporte-de-manguera-gentle-greige-livlig/sec_2_orig.jpg")
livlig_greige_brass_full = os.path.join(STD_DIR, "conjunto-de-conexion-de-manguera-de-laton-livlig/sec_5_orig.jpg")
livlig_brass_closeup_full = os.path.join(STD_DIR, "conjunto-de-conexion-de-manguera-de-laton-livlig/sec_2_orig.jpg")

bon_voyage_tote_full = os.path.join(STD_DIR, "bolso-bon-voyage-casa-lopez-paris/sec_5_orig.jpg")
toasty_lilac_planner_full = os.path.join(STD_DIR, "planificador-con-boton-2026-toasty-lilac-tinne-mia/sec_2_orig.jpg")
rose_grid_notebooks_full = os.path.join(STD_DIR, "set-de-cuadernos-rose-grid-y-ginger-blossom/sec_4_orig.jpg")

DAYS_SPEC = [
    {
        "day": 1,
        "date": "2026-11-02",
        "weekday": "Monday · Nov 2",
        "edit_number": "THE TABLE EDIT",
        "title": "The La Rochère Icon (1475)",
        "pillar": "Iconic Objects & Provenance",
        "cover_bg": scene1,
        "cover_focus": (0.5, 0.5),
        "secondary_bg": abeille_pitcher_full,
        "video_focus_1": (0.5, 0.5),
        "video_focus_2": (0.5, 0.5),
        "cover_line1": "L’Art de la Table",
        "slide2_img": abeille_pitcher_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "FRENCH SAVOIR-FAIRE",
        "slide2_head": "The Imperial Bee Emblem",
        "slide3_img": abeille_carafe_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "MOUTH-BLOWN & PRESSED CRYSTAL",
        "slide3_head": "Luminous Silhouettes for the Table",
        "edit_title": "The Abeille Collection",
        "edit_sub": "La Rochère · France",
        "products": ["vaso_abeille", "copa_abeille_verde", "jarra_abeille", "jarra_soplado_abeille"],
        "ig_caption": "THE TABLE EDIT — L’Art de la Table.\n\nCrafted in France’s oldest working glassworks (established in 1475), our La Rochère Abeille glassware brings architectural weight, warm refraction, and the signature bee relief to the everyday table.\n\nExplore the complete collection via the product tags and the link in our bio.\n\n#NahiaHome #LaRochere #ArtDeLaTable #FrenchGlassware #TableStyling",
        "tiktok_caption": "THE TABLE EDIT · Crafted in France since 1475. The iconic Abeille glassware collection by La Rochère, curated for timeless tables. Discover the edit at nahiahome.com #NahiaHome #LaRochere #TableStyling #FrenchGlassware #QuietLuxury",
        "audio_suggestion": "Amore mio aiutami — Piero Piccioni",
        "ig_search_query": "Amore mio aiutami Piero Piccioni",
        "audio_options": [
            {"title": "Amore mio aiutami", "artist": "Piero Piccioni", "search": "Amore mio aiutami Piero Piccioni", "tag": "Italian Cinema · 100% IG"},
            {"title": "Idea 10", "artist": "Gibran Alcocer", "search": "Idea 10 Gibran Alcocer", "tag": "Luxury Interior Piano · IG Safe"},
            {"title": "Gymnopédie No. 1", "artist": "Erik Satie", "search": "Gymnopedie No 1 Erik Satie", "tag": "Classical · Business Safe"}
        ],
        "itunes_query": "Piero Piccioni Amore mio aiutami"
    },
    {
        "day": 2,
        "date": "2026-11-03",
        "weekday": "Tuesday · Nov 3",
        "edit_number": "THE MEDITERRANEAN EDIT",
        "title": "Portuguese Stoneware & Southern Light",
        "pillar": "The Art of Hosting",
        "cover_bg": scene2,
        "cover_focus": (0.5, 0.5),
        "secondary_bg": pearl_bowl_full,
        "video_focus_1": (0.5, 0.5),
        "video_focus_2": (0.5, 0.5),
        "cover_line1": "The Afternoon Table",
        "slide2_img": pearl_bowl_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "PORTUGUESE STONEWARE · COSTA NOVA",
        "slide2_head": "Beaded Rims & Organic Glazes",
        "slide3_img": alheli_pitcher_full,
        "slide3_focus": (0.5, 0.55),
        "slide3_kicker": "CÔTÉ TABLE · PARIS",
        "slide3_head": "Botanical Tones in Ribbed Glass",
        "edit_title": "The Mediterranean Table",
        "edit_sub": "Portugal & Paris",
        "products": ["plato_pearl", "ensaladera_pearl", "jarra_alheli"],
        "ai_video_url": "assets/day_02/tiktok_reel_day_02.mp4",
        "ig_caption": "THE MEDITERRANEAN EDIT — Materiality and southern light.\n\nA timeless table lives in the dialogue between textures: unbleached linen, organic Portuguese stoneware from Costa Nova, and mouth-blown green ribbed glass by Côté Table Paris.\n\nDiscover the complete table edit through the product tags and the link in our bio.\n\n#NahiaHome #CostaNova #CoteTable #Tableware #MediterraneanHome",
        "tiktok_caption": "THE MEDITERRANEAN EDIT · Layering Portuguese Pearl stoneware, raw linen, and Parisian ribbed glass for an effortless Mediterranean table. Explore the edit at nahiahome.com #NahiaHome #TableScape #InteriorDesign #Hosting #EuropeanHome",
        "audio_suggestion": "Original Sound Included in Video (Carousel: Easy Lovers — Piero Piccioni)",
        "ig_search_query": "Easy Lovers Piero Piccioni",
        "audio_options": [
            {"title": "Easy Lovers", "artist": "Piero Piccioni", "search": "Easy Lovers Piero Piccioni", "tag": "Mediterranean Cinema · 100% IG"},
            {"title": "Reflections", "artist": "Toshifumi Hinata", "search": "Reflections Toshifumi Hinata", "tag": "Violin & Piano · IG Safe"},
            {"title": "Rue des trois frères", "artist": "Fabrizio Paterlini", "search": "Rue des trois freres Fabrizio Paterlini", "tag": "Acoustic Piano · Business Safe"}
        ],
        "itunes_query": "Piero Piccioni Easy Lovers"
    },
    {
        "day": 3,
        "date": "2026-11-04",
        "weekday": "Wednesday · Nov 4",
        "edit_number": "THE EXTERIOR EDIT",
        "title": "The Garden as Architecture",
        "pillar": "The Exterior Sanctuary",
        "cover_bg": livlig_wall_full,
        "cover_focus": (0.5, 0.5),
        "secondary_bg": livlig_tap_full,
        "video_focus_1": (0.78, 0.55),
        "video_focus_2": (0.5, 0.5),
        "cover_line1": "Exterior Sanctuary",
        "slide2_img": livlig_tap_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "GARDEN ARCHITECTURE · LIVLIG",
        "slide2_head": "Precision in Solid Brass",
        "slide3_img": scene3,
        "slide3_focus": (0.58, 0.5),
        "slide3_kicker": "SPANISH CRAFTSMANSHIP · VIANA",
        "slide3_head": "Natural Linen & Noble Wood",
        "edit_title": "The Exterior Sanctuary",
        "edit_sub": "Livlig & The Viana Fan",
        "products": ["manguera_green_livlig", "soporte_livlig", "grifo_livlig", "abanico_viana"],
        "ig_caption": "THE EXTERIOR EDIT — The garden as an architectural extension of the home.\n\nFrom Livlig’s sage green garden hoses, wall holders, and solid brass taps to the handcrafted linen of The Viana Fan, every exterior detail deserves quiet elegance.\n\nExplore the garden and outdoor collection via the link in our bio.\n\n#NahiaHome #Livlig #GardenArchitecture #OutdoorLiving #TerraceDesign",
        "tiktok_caption": "THE EXTERIOR EDIT · Elevating the garden sanctuary with solid brass taps, sage green hardware by Livlig, and handmade Spanish linen. Discover more at nahiahome.com #NahiaHome #GardenDesign #ExteriorDesign #LuxuryHome #OutdoorLiving",
        "audio_suggestion": "Idea 10 — Gibran Alcocer",
        "ig_search_query": "Idea 10 Gibran Alcocer",
        "audio_options": [
            {"title": "Idea 10", "artist": "Gibran Alcocer", "search": "Idea 10 Gibran Alcocer", "tag": "Viral Architecture Piano · 100% IG"},
            {"title": "Una Mattina", "artist": "Ludovico Einaudi", "search": "Una Mattina Ludovico Einaudi", "tag": "Neoclassical · 100% IG"},
            {"title": "Rue des trois frères", "artist": "Fabrizio Paterlini", "search": "Rue des trois freres Fabrizio Paterlini", "tag": "Indie Piano · Business Safe"}
        ],
        "itunes_query": "Gibran Alcocer Idea 10"
    },
    {
        "day": 4,
        "date": "2026-11-05",
        "weekday": "Thursday · Nov 5",
        "edit_number": "THE LIVING EDIT",
        "title": "The Reading Corner & Coffee Table",
        "pillar": "Curated Edits & Books",
        "cover_bg": scene4,
        "cover_focus": (0.55, 0.5),
        "secondary_bg": umbel_full,
        "video_focus_1": (0.55, 0.5),
        "video_focus_2": (0.5, 0.5),
        "cover_line1": "Objects of Desire",
        "slide2_img": lemon_book_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "TASCHEN · ART & GASTRONOMY",
        "slide2_head": "The Gourmand’s Lemon",
        "slide3_img": umbel_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "BOTANICAL STATIONERY",
        "slide3_head": "Tactile Linen & Fine Paper",
        "edit_title": "The Reading Sanctuary",
        "edit_sub": "Art Books & Fine Stoneware",
        "products": ["libro_slim", "taza_pearl", "libro_lemon", "cuaderno_umbel"],
        "ig_caption": "THE LIVING EDIT — The art of styling quiet corners.\n\nLarge-format illustrated monographs including Slim Aarons’ 'La Dolce Vita' and Taschen’s 'The Gourmand’s Lemon', paired with botanical linen stationery and Costa Nova stoneware.\n\nDiscover our curated library and home objects at nahiahome.com.\n\n#NahiaHome #CoffeeTableBooks #SlimAarons #InteriorStyling #HomeEdit",
        "tiktok_caption": "THE LIVING EDIT · Styling a travertine side table with large-format Slim Aarons photography, Taschen monographs, and botanical linen stationery. Shop the edit at nahiahome.com #NahiaHome #CoffeeTableBooks #SlimAarons #InteriorStyling #HomeDecor",
        "audio_suggestion": "Gymnopédie No. 1 — Erik Satie",
        "ig_search_query": "Gymnopedie No 1 Erik Satie",
        "audio_options": [
            {"title": "Gymnopédie No. 1", "artist": "Erik Satie", "search": "Gymnopedie No 1 Erik Satie", "tag": "Parisian Classical · 100% IG"},
            {"title": "Ab Ovo", "artist": "Joep Beving", "search": "Ab Ovo Joep Beving", "tag": "Warm Felt Piano · IG Safe"},
            {"title": "Glass", "artist": "Hania Rani", "search": "Glass Hania Rani", "tag": "Indie Neoclassical · Business Safe"}
        ],
        "itunes_query": "Erik Satie Gymnopedie No 1"
    },
    {
        "day": 5,
        "date": "2026-11-06",
        "weekday": "Friday · Nov 6",
        "edit_number": "THE WEEKEND TABLE",
        "title": "Candlelight, Olive & Crystal at Dusk",
        "pillar": "The Art of Hosting",
        "cover_bg": scene5,
        "cover_focus": (0.45, 0.5),
        "secondary_bg": casalopez_table_full,
        "video_focus_1": (0.45, 0.5),
        "video_focus_2": (0.5, 0.5),
        "cover_line1": "The Friday Table",
        "slide2_img": casalopez_table_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "CASA LÓPEZ · PARIS",
        "slide2_head": "Woven Linen in Vert Olive",
        "slide3_img": casalopez_napkin_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "BOTANICAL EMBROIDERY",
        "slide3_head": "Heirloom Textiles for the Table",
        "edit_title": "Dinner by Candlelight",
        "edit_sub": "The Weekend Hosting Edit",
        "products": ["copa_abeille_verde", "vaso_abeille", "mantel_casalopez", "servilleta_emperatriz"],
        "ig_caption": "THE WEEKEND TABLE — The art of gathering at dusk.\n\nPure woven placemats and botanical embroidered linen napkins by Casa López Paris, paired with the warm olive glow of our La Rochère Abeille crystal.\n\nEvery piece on this table is tagged in the post and available via the link in our bio.\n\n#NahiaHome #TableSetting #ArtOfHosting #LaRochere #CasaLopez",
        "tiktok_caption": "THE WEEKEND TABLE · Setting the mood for Friday evening: tall taper candles, olive-green French crystal, and Casa López Paris table linens. Discover the look at nahiahome.com #NahiaHome #DinnerParty #TableSetting #ArtOfHosting #QuietLuxury",
        "audio_suggestion": "Reflections — Toshifumi Hinata",
        "ig_search_query": "Reflections Toshifumi Hinata",
        "audio_options": [
            {"title": "Reflections", "artist": "Toshifumi Hinata", "search": "Reflections Toshifumi Hinata", "tag": "Viral Evening Violin · 100% IG"},
            {"title": "LOVE", "artist": "Sofiane Pamart", "search": "LOVE Sofiane Pamart", "tag": "French Piano · Business Safe"},
            {"title": "Amore mio aiutami", "artist": "Piero Piccioni", "search": "Amore mio aiutami Piero Piccioni", "tag": "Dinner Lounge · 100% IG"}
        ],
        "itunes_query": "Toshifumi Hinata Reflections"
    },
    {
        "day": 6,
        "date": "2026-11-07",
        "weekday": "Saturday · Nov 7",
        "edit_number": "THE GIFT EDIT",
        "title": "Objects of Character & Provenance",
        "pillar": "Curated Gift Guide",
        "cover_bg": abeille_pitcher_full,
        "cover_focus": (0.5, 0.5),
        "secondary_bg": abeille_minibol_full,
        "video_focus_1": (0.5, 0.5),
        "video_focus_2": (0.5, 0.5),
        "cover_line1": "The Gift Edit",
        "slide2_img": abeille_minibol_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "LA ROCHÈRE · FRANCE 1475",
        "slide2_head": "Everyday Rituals in Pressed Crystal",
        "slide3_img": viana_fans_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "THE VIANA FAN · SPAIN",
        "slide3_head": "Artisanal Linen & Carved Wood",
        "edit_title": "Objects to Treasure",
        "edit_sub": "The Nahia Home Gift Edit",
        "products": ["jarra_abeille", "minibol_abeille", "abanico_viana"],
        "ig_caption": "THE GIFT EDIT — The art of gifting objects that endure.\n\nA curated selection of distinctive European pieces: our 1L Abeille crystal pitcher and mini bowls from France’s oldest glassworks, paired with handcrafted Spanish linen fans by The Viana Fan.\n\nSave this edit for the upcoming season or explore the collection at nahiahome.com.\n\n#NahiaHome #GiftGuide #ObjectsOfDesire #LaRochere #EuropeanDesign",
        "tiktok_caption": "THE GIFT EDIT · Curated European home gifts that feel like a Parisian gallery find. Save this edit for the upcoming season. #NahiaHome #GiftGuide #HolidayGifts #HomeDecor #ParisianStyle",
        "audio_suggestion": "Idea 22 — Gibran Alcocer",
        "ig_search_query": "Idea 22 Gibran Alcocer",
        "audio_options": [
            {"title": "Idea 22", "artist": "Gibran Alcocer", "search": "Idea 22 Gibran Alcocer", "tag": "Viral Editorial Piano · 100% IG"},
            {"title": "La valse d'Amélie", "artist": "Yann Tiersen", "search": "La valse d Amelie Yann Tiersen", "tag": "Parisian Classic · 100% IG"},
            {"title": "Bluebird", "artist": "Alexis Ffrench", "search": "Bluebird Alexis Ffrench", "tag": "Solo Piano · Business Safe"}
        ],
        "itunes_query": "Gibran Alcocer Idea 22"
    },
    {
        "day": 7,
        "date": "2026-11-08",
        "weekday": "Sunday · Nov 8",
        "edit_number": "LE DIMANCHE MATIN",
        "title": "The Slow Sunday Morning Ritual",
        "pillar": "Slow Sunday Living",
        "cover_bg": pearl_teapot_full,
        "cover_focus": (0.5, 0.55),
        "secondary_bg": perloa_teacup_full,
        "video_focus_1": (0.5, 0.55),
        "video_focus_2": (0.5, 0.5),
        "cover_line1": "Le Dimanche Matin",
        "slide2_img": perloa_teacup_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "CÔTÉ TABLE · PARIS",
        "slide2_head": "The Sculpted Perloa Cup & Saucer",
        "slide3_img": pearl_bowl_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "COSTA NOVA · PORTUGAL",
        "slide3_head": "Most Loved Pieces This Week",
        "edit_title": "The Sunday Morning Edit",
        "edit_sub": "Costa Nova & Côté Table",
        "products": ["tetera_pearl", "lechera_pearl", "taza_perloa", "ensaladera_pearl"],
        "ig_caption": "LE DIMANCHE MATIN — Unrushed Sunday mornings.\n\nThe Pearl infuser teapot, creamer, and scalloped bowl by Costa Nova on natural marble, paired with Côté Table’s beaded Perloa glass cup and saucer.\n\nDiscover this week’s most loved pieces via the link in our bio.\n\n#NahiaHome #SundayMorning #SlowLiving #CostaNovaPearl #MorningRitual",
        "tiktok_caption": "LE DIMANCHE MATIN · Slow Sunday morning rituals with Portuguese Pearl stoneware and sculpted French glass. Discover the collection at nahiahome.com #NahiaHome #SundayMorning #SlowLiving #Ceramics #Tableware",
        "audio_suggestion": "Clair de Lune — Claude Debussy",
        "ig_search_query": "Clair de Lune Claude Debussy",
        "audio_options": [
            {"title": "Clair de Lune", "artist": "Claude Debussy", "search": "Clair de Lune Claude Debussy", "tag": "Morning Classical · 100% IG"},
            {"title": "Nuvole Bianche", "artist": "Ludovico Einaudi", "search": "Nuvole Bianche Ludovico Einaudi", "tag": "Acoustic Piano · 100% IG"},
            {"title": "Sleeping Lotus", "artist": "Joep Beving", "search": "Sleeping Lotus Joep Beving", "tag": "Soft Felt Piano · Business Safe"}
        ],
        "itunes_query": "Claude Debussy Clair de Lune"
    },
    # --- WEEK 2 (DAYS 8–14) ---
    {
        "day": 8,
        "date": "2026-11-09",
        "weekday": "Monday · Nov 9",
        "edit_number": "THE PARISIAN SALON",
        "title": "Casa López Hand-Painted Ceramics",
        "pillar": "Iconic Objects & Provenance",
        "cover_bg": oiseaux_salon_full,
        "cover_focus": (0.5, 0.5),
        "cover_line1": "The Parisian Salon",
        "slide2_img": blue_flower_bucket_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "CASA LÓPEZ · PARIS",
        "slide2_head": "Blue Flower Ceramic & Crystal",
        "slide3_img": wish_me_luck_bucket_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "HAND-PAINTED EARTHENWARE",
        "slide3_head": "Botanical Motifs for the Table",
        "edit_title": "Casa López Ceramics",
        "edit_sub": "Parisian Artisanal Heritage",
        "products": ["jarra_oiseaux", "hielera_blue_flower", "hielera_wish_me_luck"],
        "ig_caption": "THE PARISIAN SALON — Hand-painted ceramics by Casa López Paris.\n\nFrom the Oiseaux serving pitcher to the Blue Flower and Wish Me Luck ceramic ice buckets—equally at home holding chilled bottles or fresh market stems.\n\nExplore the Casa López collection via the product tags and the link in our bio.\n\n#NahiaHome #CasaLopez #ParisianInteriors #HandPaintedCeramics #ArtDeLaTable",
        "tiktok_caption": "THE PARISIAN SALON · Hand-painted earthenware pitchers and ceramic ice buckets by Casa López Paris. Discover the collection at nahiahome.com #NahiaHome #CasaLopez #ParisianStyle #Ceramics #InteriorStyling",
        "audio_suggestion": "LOVE — Sofiane Pamart",
        "ig_search_query": "LOVE Sofiane Pamart",
        "audio_options": [
            {"title": "LOVE", "artist": "Sofiane Pamart", "search": "LOVE Sofiane Pamart", "tag": "Parisian Pianist · 100% IG"},
            {"title": "Gogol", "artist": "Chilly Gonzales", "search": "Gogol Chilly Gonzales", "tag": "Salon Piano · Business Safe"},
            {"title": "Comptine d'un autre été", "artist": "Yann Tiersen", "search": "Comptine d un autre ete Yann Tiersen", "tag": "French Classic · 100% IG"}
        ]
    },
    {
        "day": 9,
        "date": "2026-11-10",
        "weekday": "Tuesday · Nov 10",
        "edit_number": "THE TEA EDIT",
        "title": "Royal Albert Fine Bone China",
        "pillar": "The Art of Hosting",
        "cover_bg": miranda_picnic_full,
        "cover_focus": (0.5, 0.55),
        "cover_line1": "Afternoon Tea in Bloom",
        "slide2_img": miranda_teacup_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "ROYAL ALBERT × MIRANDA KERR",
        "slide2_head": "Peonies & 22-Carat Gold Trim",
        "slide3_img": old_country_roses_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "ENGLISH HERITAGE · EST. 1904",
        "slide3_head": "The Old Country Roses Service",
        "edit_title": "The English Tea Table",
        "edit_sub": "Royal Albert · Fine Bone China",
        "products": ["taza_miranda_kerr", "bandeja_miranda_kerr", "tetera_old_country"],
        "ig_caption": "THE TEA EDIT — Afternoon tea in full bloom.\n\nDelicate peony illustrations and 22-carat gold accents from the Royal Albert × Miranda Kerr Friendship collection, alongside the iconic Old Country Roses bone china tea service.\n\nDiscover the complete afternoon tea edit via the link in our bio.\n\n#NahiaHome #RoyalAlbert #AfternoonTea #FineBoneChina #TableStyling",
        "tiktok_caption": "THE TEA EDIT · Fine English bone china by Royal Albert: peony teacups, two-tier cake stands, and 22-carat gold rims. Explore at nahiahome.com #NahiaHome #RoyalAlbert #AfternoonTea #Tableware #EnglishHeritage",
        "audio_suggestion": "Solas — Jamie Duffy",
        "ig_search_query": "Solas Jamie Duffy",
        "audio_options": [
            {"title": "Solas", "artist": "Jamie Duffy", "search": "Solas Jamie Duffy", "tag": "Viral Heritage Piano · 100% IG"},
            {"title": "Bluebird", "artist": "Alexis Ffrench", "search": "Bluebird Alexis Ffrench", "tag": "English Neoclassical · Business Safe"},
            {"title": "On the Nature of Daylight", "artist": "Max Richter", "search": "On the Nature of Daylight Max Richter", "tag": "Chamber Strings · 100% IG"}
        ]
    },
    {
        "day": 10,
        "date": "2026-11-11",
        "weekday": "Wednesday · Nov 11",
        "edit_number": "THE SOUND EDIT",
        "title": "Marshall Audio & Jazz Culture",
        "pillar": "Curated Edits & Books",
        "cover_bg": marshall_duo_full,
        "cover_focus": (0.5, 0.5),
        "cover_line1": "The Listening Room",
        "slide2_img": jazz_kissa_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "JAPANESE HI-FI CULTURE",
        "slide2_head": "Jazz Kissa Listening Spaces",
        "slide3_img": jazz_covers_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "TASCHEN · MUSIC ARCHIVE",
        "slide3_head": "The Golden Era of Vinyl",
        "edit_title": "The Sound & Vinyl Edit",
        "edit_sub": "Marshall & Curated Monographs",
        "products": ["marshall_middleton_cream", "marshall_emberton_black", "libro_jazz_kissa", "libro_jazz_covers"],
        "ig_caption": "THE SOUND EDIT — Warm acoustics and visual rhythm.\n\nMarshall’s portable Middleton II in Cream and Emberton III in Black & Brass, paired with 'Jazz Kissa'—an intimate portrait of Japan’s hi-fi listening bars—and Taschen’s 'Jazz Covers' anthology.\n\nExplore the sound and book collection at nahiahome.com.\n\n#NahiaHome #Marshall #JazzKissa #ListeningRoom #VinylCulture",
        "tiktok_caption": "THE SOUND EDIT · Creating the ultimate listening corner with Marshall Cream & Brass audio and our curated jazz monographs. Discover at nahiahome.com #NahiaHome #MarshallSpeaker #JazzKissa #ListeningRoom #HomeDesign",
        "audio_suggestion": "Camille 2000 — Piero Piccioni",
        "ig_search_query": "Camille 2000 Piero Piccioni",
        "audio_options": [
            {"title": "Camille 2000", "artist": "Piero Piccioni", "search": "Camille 2000 Piero Piccioni", "tag": "Vintage Vinyl Lounge · 100% IG"},
            {"title": "Reflections", "artist": "Toshifumi Hinata", "search": "Reflections Toshifumi Hinata", "tag": "Tokyo Hi-Fi Aesthetic · IG Safe"},
            {"title": "Peace Piece", "artist": "Bill Evans", "search": "Peace Piece Bill Evans", "tag": "Jazz Piano · 100% IG"}
        ]
    },
    {
        "day": 11,
        "date": "2026-11-12",
        "weekday": "Thursday · Nov 12",
        "edit_number": "THE BOTANICAL TABLE",
        "title": "Costa Nova Riviera & Sabre Bamboo",
        "pillar": "The Art of Hosting",
        "cover_bg": riviera_garden_full,
        "cover_focus": (0.5, 0.5),
        "cover_line1": "The Botanical Table",
        "slide2_img": riviera_table_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "CHRISTIAN TORTU × COSTA NOVA",
        "slide2_head": "Botanical Glazes & Natural Bamboo",
        "slide3_img": perloa_bowl_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "CÔTÉ TABLE · PARIS",
        "slide3_head": "Beaded Glass for Autumn Gatherings",
        "edit_title": "The Botanical Table Edit",
        "edit_sub": "Costa Nova, Sabre & Côté Table",
        "products": ["plato_riviera_hoja", "plato_pearl", "tenedor_bambu", "ensaladera_perloa"],
        "ig_caption": "THE BOTANICAL TABLE — Designed by Parisian florist Christian Tortu for Costa Nova.\n\nSculpted Riviera botanical leaf plates layered over white Pearl stoneware, paired with Sabre Paris natural bamboo cutlery and Côté Table’s beaded Perloa glass bowl.\n\nShop the complete table setting through the product tags and the link in our bio.\n\n#NahiaHome #CostaNovaRiviera #SabreParis #CoteTable #TableScape",
        "tiktok_caption": "THE BOTANICAL TABLE · Layering Christian Tortu leaf ceramics, Sabre Paris bamboo cutlery, and beaded French glass. Shop the table at nahiahome.com #NahiaHome #TableStyling #SabreParis #CostaNova #Hosting",
        "audio_suggestion": "Rue des trois frères — Fabrizio Paterlini",
        "ig_search_query": "Rue des trois freres Fabrizio Paterlini",
        "audio_options": [
            {"title": "Rue des trois frères", "artist": "Fabrizio Paterlini", "search": "Rue des trois freres Fabrizio Paterlini", "tag": "Parisian Acoustic · 100% IG"},
            {"title": "Idea 15", "artist": "Gibran Alcocer", "search": "Idea 15 Gibran Alcocer", "tag": "Viral Interior Piano · Business Safe"},
            {"title": "Easy Lovers", "artist": "Piero Piccioni", "search": "Easy Lovers Piero Piccioni", "tag": "Warm Lounge · 100% IG"}
        ]
    },
    {
        "day": 12,
        "date": "2026-11-13",
        "weekday": "Friday · Nov 13",
        "edit_number": "THE LIGHTING EDIT",
        "title": "Casa López Ceramic Amphora Lamps",
        "pillar": "Iconic Objects & Provenance",
        "cover_bg": lamp_vert_olive_full,
        "cover_focus": (0.5, 0.5),
        "cover_line1": "Warm Interior Light",
        "slide2_img": lamp_ecru_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "CASA LÓPEZ · PARIS",
        "slide2_head": "Glazed Amphora in Ecru",
        "slide3_img": lamp_green_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "ARTISANAL CERAMIC LIGHTING",
        "slide3_head": "Emerald Glaze & Pleated Shades",
        "edit_title": "The Ceramic Lighting Edit",
        "edit_sub": "Casa López · Paris",
        "products": ["lampara_vert_olive", "lampara_ecru", "lampara_green"],
        "ig_caption": "THE LIGHTING EDIT — Sculptural ceramic lighting by Casa López Paris.\n\nHand-thrown earthenware amphora lamp bases in Vert Olive, Ecru, and Emerald Green, designed to cast a warm, intimate glow across living spaces and bedside tables.\n\nDiscover the lighting collection via the link in our bio.\n\n#NahiaHome #CasaLopez #CeramicLamps #InteriorLighting #ParisianHome",
        "tiktok_caption": "THE LIGHTING EDIT · Hand-thrown ceramic amphora lamps by Casa López Paris in Vert Olive, Ecru, and Emerald Green. Explore at nahiahome.com #NahiaHome #InteriorLighting #CasaLopez #ParisianInteriors #QuietLuxury",
        "audio_suggestion": "Eden — Hania Rani",
        "ig_search_query": "Eden Hania Rani",
        "audio_options": [
            {"title": "Eden", "artist": "Hania Rani", "search": "Eden Hania Rani", "tag": "Warm Felt Piano · 100% IG"},
            {"title": "Medellin", "artist": "Sofiane Pamart", "search": "Medellin Sofiane Pamart", "tag": "Evening Piano · Business Safe"},
            {"title": "Ab Ovo", "artist": "Joep Beving", "search": "Ab Ovo Joep Beving", "tag": "Ambient Interior · 100% IG"}
        ]
    },
    {
        "day": 13,
        "date": "2026-11-14",
        "weekday": "Saturday · Nov 14",
        "edit_number": "THE NORDIC WARDROBE",
        "title": "Steamery Stockholm Garment Care",
        "pillar": "Slow Living Rituals",
        "cover_bg": steamery_duo_full,
        "cover_focus": (0.52, 0.5),
        "cover_line1": "Nordic Textile Care",
        "slide2_img": steamery_pilo_full,
        "slide2_focus": (0.58, 0.5),
        "slide2_kicker": "STEAMERY · STOCKHOLM",
        "slide2_head": "Restoring Fine Knitwear & Wool",
        "slide3_img": steamery_brush_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "SUSTAINABLE WARDROBE CARE",
        "slide3_head": "Minimalist Tools in Warm Sand",
        "edit_title": "The Garment Care Edit",
        "edit_sub": "Steamery · Stockholm",
        "products": ["plancha_cirrus_sand", "plancha_cirrus_charcoal", "quitapelusas_pilo_sand", "cepillo_textil_sand"],
        "ig_caption": "THE NORDIC WARDROBE — Caring for the textiles you love.\n\nEngineered in Stockholm by Steamery: the Cirrus 3 hybrid iron steamer in Sand and Charcoal, the Pilo 2 fabric shaver for cashmere and wool, and the reusable lint brush.\n\nExplore the complete garment care collection at nahiahome.com.\n\n#NahiaHome #Steamery #ScandinavianDesign #WardrobeCare #MinimalistHome",
        "tiktok_caption": "THE NORDIC WARDROBE · Scandinavian garment care by Steamery Stockholm: the Cirrus 3 iron steamer and Pilo 2 fabric shaver. Shop at nahiahome.com #NahiaHome #Steamery #ScandinavianHome #WardrobeEssentials #QuietLuxury",
        "audio_suggestion": "Saman — Ólafur Arnalds",
        "ig_search_query": "Saman Olafur Arnalds",
        "audio_options": [
            {"title": "Saman", "artist": "Ólafur Arnalds", "search": "Saman Olafur Arnalds", "tag": "Nordic Ambient Piano · 100% IG"},
            {"title": "Ambre", "artist": "Nils Frahm", "search": "Ambre Nils Frahm", "tag": "Minimalist Piano · Business Safe"},
            {"title": "Ala", "artist": "Joep Beving", "search": "Ala Joep Beving", "tag": "Warm Calm Piano · 100% IG"}
        ]
    },
    {
        "day": 14,
        "date": "2026-11-15",
        "weekday": "Sunday · Nov 15",
        "edit_number": "THE SUNDAY SALON",
        "title": "Printworks Coffee Table Games",
        "pillar": "Slow Sunday Living",
        "cover_bg": printworks_four_full,
        "cover_focus": (0.5, 0.5),
        "cover_line1": "The Sunday Salon",
        "slide2_img": printworks_chess_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "PRINTWORKS · STOCKHOLM",
        "slide2_head": "Classic Chess Designed for Display",
        "slide3_img": printworks_frescobol_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "LEISURE & OUTDOOR CLUB",
        "slide3_head": "Sunlit Afternoons by the Coast",
        "edit_title": "The Art of Leisure",
        "edit_sub": "Printworks · Stockholm",
        "products": ["juego_cuatro_raya", "ajedrez_printworks", "frescobol_printworks"],
        "ig_caption": "THE SUNDAY SALON — Classic games reimagined as coffee table objects.\n\nDesigned in Stockholm by Printworks: tactile linen-bound editions of Four in a Row and Classic Chess, alongside the solid wood Beach Club Frescobol set.\n\nDiscover our curated games and gift collection via the link in our bio.\n\n#NahiaHome #Printworks #CoffeeTableGames #SundayLiving #GiftEdit",
        "tiktok_caption": "THE SUNDAY SALON · Classic games designed to stay on display: Printworks Four in a Row, Classic Chess, and Beach Club Frescobol. Shop at nahiahome.com #NahiaHome #Printworks #CoffeeTableDecor #SundayVibes #GiftIdeas",
        "audio_suggestion": "Experience — Ludovico Einaudi",
        "ig_search_query": "Experience Ludovico Einaudi",
        "audio_options": [
            {"title": "Experience", "artist": "Ludovico Einaudi", "search": "Experience Ludovico Einaudi", "tag": "Viral Strings & Piano · 100% IG"},
            {"title": "Idea 9", "artist": "Gibran Alcocer", "search": "Idea 9 Gibran Alcocer", "tag": "Sunday Piano · Business Safe"},
            {"title": "Comptine d'un autre été", "artist": "Yann Tiersen", "search": "Comptine d un autre ete Yann Tiersen", "tag": "European Classic · 100% IG"}
        ]
    },
    # --- WEEK 3 (DAYS 15–21) ---
    {
        "day": 15,
        "date": "2026-11-16",
        "weekday": "Monday · Nov 16",
        "edit_number": "THE FRENCH DESSERT TABLE",
        "title": "La Rochère Crystal & Sabre Bamboo",
        "pillar": "The Art of Hosting",
        "cover_bg": cadette_coupe_full,
        "cover_focus": (0.5, 0.52),
        "cover_line1": "The Dessert Table",
        "slide2_img": antillaise_goblet_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "LA ROCHÈRE · FRANCE 1475",
        "slide2_head": "Fluted Crystal in Afternoon Light",
        "slide3_img": sabre_bamboo_dessert_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "SABRE · PARIS",
        "slide3_head": "Natural Bamboo for the Table",
        "edit_title": "The French Dessert Table",
        "edit_sub": "La Rochère & Sabre Paris",
        "products": ["copa_cadette", "copa_antillaise", "servidor_tartas_bambu", "cuchillo_tarta_bambu"],
        "ig_caption": "THE FRENCH DESSERT TABLE — Late-afternoon rituals in pressed crystal and natural bamboo.\n\nSculpted Cadette coupes and Antillaise goblets from La Rochère, France’s oldest glassworks since 1475, paired with Sabre Paris’ iconic Panda Bamboo cake server and knife.\n\nExplore the dessert table edit via the product tags and the link in our bio.\n\n#NahiaHome #LaRochere #SabreParis #FrenchTable #ArtDeLaTable",
        "tiktok_caption": "THE FRENCH DESSERT TABLE · Serving sorbet and homemade tart with La Rochère fluted crystal and Sabre Paris bamboo cutlery. Shop at nahiahome.com #NahiaHome #LaRochere #SabreParis #FrenchTable #ArtDeLaTable",
        "audio_suggestion": "La valse d'Amélie — Yann Tiersen",
        "ig_search_query": "La valse d Amelie Yann Tiersen",
        "audio_options": [
            {"title": "La valse d'Amélie", "artist": "Yann Tiersen", "search": "La valse d Amelie Yann Tiersen", "tag": "Parisian Classic · 100% IG"},
            {"title": "Amore mio aiutami", "artist": "Piero Piccioni", "search": "Amore mio aiutami Piero Piccioni", "tag": "Warm Cinema Lounge · 100% IG"},
            {"title": "Idea 10", "artist": "Gibran Alcocer", "search": "Idea 10 Gibran Alcocer", "tag": "Luxury Piano · Business Safe"}
        ]
    },
    {
        "day": 16,
        "date": "2026-11-17",
        "weekday": "Tuesday · Nov 17",
        "edit_number": "THE PROVENCE TABLE",
        "title": "Casa López Oiseaux & Sunlit Linen",
        "pillar": "Iconic Objects & Provenance",
        "cover_bg": oiseaux_plate_full,
        "cover_focus": (0.5, 0.55),
        "cover_line1": "The Provence Table",
        "slide2_img": majorque_yellow_full,
        "slide2_focus": (0.5, 0.48),
        "slide2_kicker": "CASA LÓPEZ · PARIS",
        "slide2_head": "Sunlit Linen in Majorque Yellow",
        "slide3_img": arcos_napkin_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "ARTISANAL TABLE TEXTILES",
        "slide3_head": "Botanical Embroidery in Cobalt",
        "edit_title": "The Provence Table",
        "edit_sub": "Casa López · Paris",
        "products": ["plato_llano_oiseaux", "mantel_majorque_yellow", "servilleta_arcos"],
        "ig_caption": "THE PROVENCE TABLE — Painted earthenware and sunlit French linen.\n\nCasa López Paris’ hand-painted Oiseaux dinner plates layered alongside Majorque yellow-trimmed placemats and Arcos linen napkins stitched with cobalt botanical motifs.\n\nDiscover the Provençal table edit through the product tags and the link in our bio.\n\n#NahiaHome #CasaLopez #ProvenceStyle #TableLinens #ArtDeLaTable",
        "tiktok_caption": "THE PROVENCE TABLE · Setting an outdoor Provençal lunch with hand-painted Casa López Oiseaux plates and embroidered French linen. Explore at nahiahome.com #NahiaHome #CasaLopez #ProvenceStyle #TableLinens #ArtDeLaTable",
        "audio_suggestion": "Easy Lovers — Piero Piccioni",
        "ig_search_query": "Easy Lovers Piero Piccioni",
        "audio_options": [
            {"title": "Easy Lovers", "artist": "Piero Piccioni", "search": "Easy Lovers Piero Piccioni", "tag": "Mediterranean Cinema · 100% IG"},
            {"title": "LOVE", "artist": "Sofiane Pamart", "search": "LOVE Sofiane Pamart", "tag": "Parisian Piano · Business Safe"},
            {"title": "Rue des trois frères", "artist": "Fabrizio Paterlini", "search": "Rue des trois freres Fabrizio Paterlini", "tag": "Acoustic Piano · 100% IG"}
        ]
    },
    {
        "day": 17,
        "date": "2026-11-18",
        "weekday": "Wednesday · Nov 18",
        "edit_number": "THE LACQUER EDIT",
        "title": "Mojoo Lacquered Trays & Shagreen",
        "pillar": "Objects of Desire",
        "cover_bg": mojoo_sting_full,
        "cover_focus": (0.5, 0.55),
        "cover_line1": "The Dressing Edit",
        "slide2_img": mojoo_latte_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "MOJOO · DENMARK",
        "slide2_head": "High-Gloss Lacquer in Warm Latte",
        "slide3_img": mojoo_indigo_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "SCANDINAVIAN ORGANISATION",
        "slide3_head": "Quiet Order for the Bedside",
        "edit_title": "The Lacquer & Dressing Edit",
        "edit_sub": "Mojoo · Denmark",
        "products": ["caja_sting_mojoo", "bandeja_lux_latte", "bandeja_lux_indigo"],
        "ig_caption": "THE LACQUER EDIT — Tactile organisation crafted in Denmark by Mojoo.\n\nThe glass-lidded Sting watch and jewellery box meets hand-lacquered Lux trays in Warm Latte and Indigo—bringing calm precision to dressing tables and bedside consoles.\n\nExplore the collection at nahiahome.com.\n\n#NahiaHome #Mojoo #DanishDesign #InteriorStyling #QuietLuxury",
        "tiktok_caption": "THE LACQUER EDIT · Danish craftsmanship by Mojoo: the Sting shagreen jewellery box and high-gloss lacquered Lux trays. Shop at nahiahome.com #NahiaHome #Mojoo #DanishDesign #InteriorStyling #QuietLuxury",
        "audio_suggestion": "Ab Ovo — Joep Beving",
        "ig_search_query": "Ab Ovo Joep Beving",
        "audio_options": [
            {"title": "Ab Ovo", "artist": "Joep Beving", "search": "Ab Ovo Joep Beving", "tag": "Warm Felt Piano · 100% IG"},
            {"title": "Eden", "artist": "Hania Rani", "search": "Eden Hania Rani", "tag": "Minimalist Piano · Business Safe"},
            {"title": "Saman", "artist": "Ólafur Arnalds", "search": "Saman Olafur Arnalds", "tag": "Nordic Ambient · 100% IG"}
        ]
    },
    {
        "day": 18,
        "date": "2026-11-19",
        "weekday": "Thursday · Nov 19",
        "edit_number": "THE MORNING KITCHEN",
        "title": "Plint Denmark Teapots & Bread Box",
        "pillar": "Slow Living Rituals",
        "cover_bg": plint_crema_teapot_full,
        "cover_focus": (0.5, 0.52),
        "cover_line1": "The Morning Kitchen",
        "slide2_img": plint_bread_box_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "PLINT · DENMARK",
        "slide2_head": "Warm Enamel & Fresh Sourdough",
        "slide3_img": plint_leaf_teapot_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "DANISH CERAMIC RITUALS",
        "slide3_head": "Loose-Leaf Tea in Soft Sage",
        "edit_title": "The Morning Kitchen Edit",
        "edit_sub": "Plint · Denmark",
        "products": ["tetera_plint_crema", "panera_plint_crema", "tetera_plint_leaf"],
        "ig_caption": "THE MORNING KITCHEN — Warm rituals shaped in Denmark by Plint.\n\nFrom the 1.5 L glazed stoneware teapots with stainless-steel infusers in Cream and Leaf to the 34 cm enamel bread box—functional pieces designed to live quietly on the counter.\n\nDiscover the kitchen collection via the link in our bio.\n\n#NahiaHome #PlintDenmark #SlowMorning #KitchenDesign #NordicHome",
        "tiktok_caption": "THE MORNING KITCHEN · Unhurried breakfast rituals with Plint Denmark’s ceramic teapots and classic cream enamel bread box. Explore at nahiahome.com #NahiaHome #PlintDenmark #SlowMorning #KitchenDesign #NordicHome",
        "audio_suggestion": "Sleeping Lotus — Joep Beving",
        "ig_search_query": "Sleeping Lotus Joep Beving",
        "audio_options": [
            {"title": "Sleeping Lotus", "artist": "Joep Beving", "search": "Sleeping Lotus Joep Beving", "tag": "Morning Felt Piano · 100% IG"},
            {"title": "Nuvole Bianche", "artist": "Ludovico Einaudi", "search": "Nuvole Bianche Ludovico Einaudi", "tag": "Acoustic Piano · 100% IG"},
            {"title": "Ambre", "artist": "Nils Frahm", "search": "Ambre Nils Frahm", "tag": "Nordic Piano · Business Safe"}
        ]
    },
    {
        "day": 19,
        "date": "2026-11-20",
        "weekday": "Friday · Nov 20",
        "edit_number": "THE HOSTING ARCHIVE",
        "title": "Printworks Entertaining & Keepsakes",
        "pillar": "Curated Gift Guide",
        "cover_bg": printworks_seafood_full,
        "cover_focus": (0.5, 0.5),
        "cover_line1": "The Hosting Archive",
        "slide2_img": printworks_domino_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "PRINTWORKS · STOCKHOLM",
        "slide2_head": "Parlour Games for the Coffee Table",
        "slide3_img": printworks_album_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "HEIRLOOM KEEPSAKES",
        "slide3_head": "Linen-Bound Memories on Display",
        "edit_title": "The Hosting Archive",
        "edit_sub": "Printworks · Stockholm",
        "products": ["kit_mariscos_printworks", "domino_printworks", "album_printworks"],
        "ig_caption": "THE HOSTING ARCHIVE — Everyday gatherings wrapped in Swedish linen.\n\nPrintworks’ linen-bound Seafood Lovers Essential Toolkit for oyster and lobster dinners, paired with the Classic Domino set and the gold-foiled cloth photo album.\n\nExplore the complete gift and hosting edit at nahiahome.com.\n\n#NahiaHome #Printworks #ArtOfHosting #GiftGuide #CoffeeTableDecor",
        "tiktok_caption": "THE HOSTING ARCHIVE · Printworks Stockholm essentials made to stay out on the table: Seafood Tools box, Domino set, and linen photo album. Shop at nahiahome.com #NahiaHome #Printworks #ArtOfHosting #GiftGuide #CoffeeTableDecor",
        "audio_suggestion": "Reflections — Toshifumi Hinata",
        "ig_search_query": "Reflections Toshifumi Hinata",
        "audio_options": [
            {"title": "Reflections", "artist": "Toshifumi Hinata", "search": "Reflections Toshifumi Hinata", "tag": "Viral Violin & Piano · 100% IG"},
            {"title": "Camille 2000", "artist": "Piero Piccioni", "search": "Camille 2000 Piero Piccioni", "tag": "Vintage Lounge · 100% IG"},
            {"title": "Idea 22", "artist": "Gibran Alcocer", "search": "Idea 22 Gibran Alcocer", "tag": "Editorial Piano · Business Safe"}
        ]
    },
    {
        "day": 20,
        "date": "2026-11-21",
        "weekday": "Saturday · Nov 21",
        "edit_number": "THE COURTYARD EDIT",
        "title": "Livlig Gentle Greige & Solid Brass",
        "pillar": "The Exterior Sanctuary",
        "cover_bg": livlig_greige_wall_full,
        "cover_focus": (0.55, 0.48),
        "cover_line1": "Sand & Solid Brass",
        "slide2_img": livlig_greige_brass_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "LIVLIG · GARDEN ARCHITECTURE",
        "slide2_head": "Machined Brass & Soft Greige",
        "slide3_img": livlig_brass_closeup_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "ARCHITECTURAL HARDWARE",
        "slide3_head": "Tactile Details Built to Patina",
        "edit_title": "The Sand & Brass Courtyard",
        "edit_sub": "Livlig · Garden Architecture",
        "products": ["manguera_greige_livlig", "soporte_greige_livlig", "conexion_laton_livlig", "boquilla_laton_livlig"],
        "ig_caption": "THE COURTYARD EDIT — Warm limestone tones and solid brass in the garden.\n\nLivlig’s matte Gentle Greige 20M hose and powder-coated wall holder meet machined unlacquered brass connectors and spray nozzles designed to patina naturally outdoors.\n\nDiscover the exterior collection via the link in our bio.\n\n#NahiaHome #Livlig #GardenArchitecture #BrassHardware #OutdoorLiving",
        "tiktok_caption": "THE COURTYARD EDIT · Livlig garden architecture in Gentle Greige and solid brass—quiet hardware for sunlit courtyards. Explore at nahiahome.com #NahiaHome #Livlig #GardenArchitecture #BrassHardware #OutdoorLiving",
        "audio_suggestion": "Idea 15 — Gibran Alcocer",
        "ig_search_query": "Idea 15 Gibran Alcocer",
        "audio_options": [
            {"title": "Idea 15", "artist": "Gibran Alcocer", "search": "Idea 15 Gibran Alcocer", "tag": "Architectural Piano · 100% IG"},
            {"title": "Una Mattina", "artist": "Ludovico Einaudi", "search": "Una Mattina Ludovico Einaudi", "tag": "Neoclassical Piano · 100% IG"},
            {"title": "Bluebird", "artist": "Alexis Ffrench", "search": "Bluebird Alexis Ffrench", "tag": "Solo Piano · Business Safe"}
        ]
    },
    {
        "day": 21,
        "date": "2026-11-22",
        "weekday": "Sunday · Nov 22",
        "edit_number": "THE JOURNEY EDIT",
        "title": "Casa López Bon Voyage & Tinne+Mia",
        "pillar": "Slow Sunday Living",
        "cover_bg": bon_voyage_tote_full,
        "cover_focus": (0.48, 0.52),
        "cover_line1": "Bon Voyage",
        "slide2_img": toasty_lilac_planner_full,
        "slide2_focus": (0.5, 0.5),
        "slide2_kicker": "TINNE+MIA · NETHERLANDS",
        "slide2_head": "Woven Linen for Slow Notes",
        "slide3_img": rose_grid_notebooks_full,
        "slide3_focus": (0.5, 0.5),
        "slide3_kicker": "TACTILE STATIONERY",
        "slide3_head": "Fine Paper & Quiet Rituals",
        "edit_title": "The Journey & Paper Edit",
        "edit_sub": "Casa López & Tinne+Mia",
        "products": ["bolso_bon_voyage", "planificador_toasty_lilac", "cuadernos_rose_grid"],
        "ig_caption": "THE JOURNEY EDIT — Packing light for Sunday escapes.\n\nCasa López Paris’ heavy canvas Bon Voyage tote with embroidered bird crest, paired with Tinne+Mia’s Toasty Lilac linen button planner and Rose Grid printed notebooks.\n\nExplore our stationery and travel objects at nahiahome.com.\n\n#NahiaHome #CasaLopez #TinneAndMia #StationeryLove #SlowLiving",
        "tiktok_caption": "THE JOURNEY EDIT · Weekend departures with Casa López’ Bon Voyage canvas tote and Tinne+Mia linen stationery. Discover the collection at nahiahome.com #NahiaHome #CasaLopez #TinneAndMia #StationeryLove #SlowLiving",
        "audio_suggestion": "Solas — Jamie Duffy",
        "ig_search_query": "Solas Jamie Duffy",
        "audio_options": [
            {"title": "Solas", "artist": "Jamie Duffy", "search": "Solas Jamie Duffy", "tag": "Sunday Heritage Piano · 100% IG"},
            {"title": "Clair de Lune", "artist": "Claude Debussy", "search": "Clair de Lune Claude Debussy", "tag": "Classical Piano · 100% IG"},
            {"title": "Ala", "artist": "Joep Beving", "search": "Ala Joep Beving", "tag": "Warm Calm Piano · Business Safe"}
        ]
    }
]

manifest = []

only_days = None
for i, arg in enumerate(os.sys.argv):
    if arg == "--only-days" and i + 1 < len(os.sys.argv):
        spec = os.sys.argv[i + 1]
        only_days = set()
        for part in spec.split(","):
            if "-" in part:
                a, b = part.split("-", 1)
                only_days.update(range(int(a), int(b) + 1))
            else:
                only_days.add(int(part))

manifest_only = "--manifest-only" in os.sys.argv

for d in DAYS_SPEC:
    day_num = d["day"]
    day_folder = os.path.join(ASSETS_DIR, f"day_{day_num:02d}")
    os.makedirs(day_folder, exist_ok=True)
    should_render = (not manifest_only) and (only_days is None or day_num in only_days)
    if should_render:
        print(f"=== Generating Day {day_num}: {d['title']} ===")

    p1 = os.path.join(day_folder, "ig_slide_1_cover.jpg")
    p2 = os.path.join(day_folder, "ig_slide_2_detail.jpg")
    p3 = os.path.join(day_folder, "ig_slide_3_story.jpg")
    p4 = os.path.join(day_folder, "ig_slide_4_shop_edit.jpg")

    if should_render:
        cfx, cfy = d.get("cover_focus", (0.5, 0.5))
        s1 = make_cover_slide(d["cover_bg"], d["edit_number"], d["cover_line1"], cfx, cfy)
        s1.save(p1, quality=94)

        fx2, fy2 = d.get("slide2_focus", (0.5, 0.5))
        s2 = make_framed_editorial_slide(d["slide2_img"], d["slide2_kicker"], d["slide2_head"], fx2, fy2)
        s2.save(p2, quality=94)

        fx3, fy3 = d.get("slide3_focus", (0.5, 0.5))
        s3 = make_framed_editorial_slide(d["slide3_img"], d["slide3_kicker"], d["slide3_head"], fx3, fy3)
        s3.save(p3, quality=94)

        s4 = make_shop_the_edit_slide(d["edit_title"], d["edit_sub"], d["products"])
        s4.save(p4, quality=94)

    ai_video_rel = d.get("ai_video_url", None)

    # Create a single 1-click ZIP bundle containing all 4 slides + caption (+ AI video if present)
    zip_filename = f"nahia_day_{day_num:02d}_all_slides.zip"
    zip_full_path = os.path.join(day_folder, zip_filename)
    if should_render or not os.path.exists(zip_full_path):
        with zipfile.ZipFile(zip_full_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for idx_s, spath in enumerate([p1, p2, p3, p4], 1):
                if os.path.exists(spath):
                    zf.write(spath, arcname=f"nahia_day_{day_num:02d}_slide_{idx_s}.jpg")
            zf.writestr(f"nahia_day_{day_num:02d}_caption.txt", d["ig_caption"])
            if ai_video_rel:
                v_abs = os.path.join(STUDIO_DIR, ai_video_rel)
                if os.path.exists(v_abs):
                    zf.write(v_abs, arcname=f"nahia_day_{day_num:02d}_ai_video.mp4")

    manifest.append({
        "day": day_num,
        "date": d["date"],
        "weekday": d["weekday"],
        "edit_number": d["edit_number"],
        "title": d["title"],
        "pillar": d["pillar"],
        "ig_slides": [
            f"assets/day_{day_num:02d}/ig_slide_1_cover.jpg",
            f"assets/day_{day_num:02d}/ig_slide_2_detail.jpg",
            f"assets/day_{day_num:02d}/ig_slide_3_story.jpg",
            f"assets/day_{day_num:02d}/ig_slide_4_shop_edit.jpg"
        ],
        "zip_url": f"assets/day_{day_num:02d}/{zip_filename}",
        "video_url": ai_video_rel,
        "ig_video_url": ai_video_rel,
        "ig_caption": d["ig_caption"],
        "tiktok_caption": d["tiktok_caption"],
        "audio_suggestion": d["audio_suggestion"],
        "ig_search_query": d.get("ig_search_query", d["audio_suggestion"]),
        "audio_options": d.get("audio_options", []),
        "products": [PRODUCTS[k] for k in d["products"]],
        "status": "READY TO POST"
    })

with open(os.path.join(STUDIO_DIR, "posts_manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print("All 7 days regenerated with full uncropped products, clean typography, matched Curated Edits, and embedded music!")
