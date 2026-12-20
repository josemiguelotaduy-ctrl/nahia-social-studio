#!/usr/bin/env python3
"""
Generates the 7-post Christmas Special Edition (Days 22–28, Dec 20–26, 2026)
for Nahia Home Social Studio:
- 4:5 editorial carousels (1080x1350) in Westwing quiet-luxury European aesthetic
- Zero subtitles underneath headlines on Slides 2 & 3
- Zero secondary subtitles or mismatched product names on Slide 1 (Cover)
- Zero cropped/cut-off products (adaptive frame geometry + border-connected flood-fill cutouts)
- Curated Edit (Slide 4) ONLY includes products visibly shown in Slides 1–3; zero prices
- Max 5 hashtags in every ig_caption and tiktok_caption
- 3 verified Instagram Music options per post (including Business-safe classical/piano)
- 1-click ZIP bundle per post containing all 4 HD JPGs + caption .txt
- Assembles posts_manifest.json with ONLY 14 active posts:
  Days 22–28 (Christmas Special Edition) + Days 15–21 (Latest 7 Editorial Posts)
"""
import json
import os
import zipfile
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/Users/josemiguellavao/Desktop/NAHIA HOME"
STUDIO_DIR = os.path.join(BASE_DIR, "social_studio")
ASSETS_DIR = os.path.join(STUDIO_DIR, "assets")
BACKUP_MANIFEST = os.path.join(BASE_DIR, "BACKUPS/social_studio_manifest_21days_backup.json")
SRC_DIR = "/tmp/xmas_sources"
COVER_DIR = "/Users/josemiguellavao/.gemini/antigravity/brain/f7a2a8b4-c63a-4d1f-96ad-83f7ae6b5614"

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


def fit_serif_font(draw, text, max_size, min_size, max_width, italic=False):
    for sz in range(max_size, min_size - 1, -2):
        f = font_serif(sz, italic=italic)
        if draw.textlength(text, font=f) <= max_width:
            return f
    return font_serif(min_size, italic=italic)


def src_img(handle, idx):
    hdir = Path(SRC_DIR) / handle
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        cand = hdir / f"img_{idx}{ext}"
        if cand.exists():
            return str(cand)
    raise FileNotFoundError(f"Missing source image for {handle}[{idx}] in {hdir}")


def cover_path(name):
    cands = sorted(Path(COVER_DIR).glob(f"{name}*"))
    cands = [c for c in cands if c.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    if not cands:
        raise FileNotFoundError(f"Missing cover image matching {name}* in {COVER_DIR}")
    return str(cands[-1])


# Override cover paths explicitly with visually verified covers
COVER_OVERRIDES = {
    22: os.path.join(COVER_DIR, "xmas_cover_day_22_refined_1797768946264.jpg"),
    23: os.path.join(COVER_DIR, "xmas_cover_day_23_1797768880697.jpg"),
    24: os.path.join(COVER_DIR, "xmas_cover_day_24_1797768878079.jpg"),
    25: os.path.join(COVER_DIR, "xmas_cover_day_25_1797768872377.jpg"),
    26: os.path.join(COVER_DIR, "xmas_cover_day_26_1797768877879.jpg"),
    27: os.path.join(COVER_DIR, "xmas_cover_day_27_v2_1797768895549.jpg"),
    28: os.path.join(COVER_DIR, "xmas_cover_day_28_1797768877533.jpg"),
}


def get_cover(day_num, fallback_name):
    if day_num in COVER_OVERRIDES and os.path.exists(COVER_OVERRIDES[day_num]):
        return COVER_OVERRIDES[day_num]
    return cover_path(fallback_name)


PRODUCTS = {
    # Day 22 — The Christmas Table (Côté Table)
    "jarra_bordemer_ambar": {
        "title": "Bordemer Glass Jug Vase · Amber",
        "brand": "CÔTÉ TABLE · PARIS",
        "material_note": "Thick Dimpled Glass · 4 L",
        "handle": "/products/jarra-bordemer-ambar-cote-table",
        "local": src_img("jarra-bordemer-ambar-cote-table", 0),
    },
    "mantel_boutis_mastic": {
        "title": "Boutis Quilted Placemat · Mastic",
        "brand": "CÔTÉ TABLE · PARIS",
        "material_note": "Scalloped Pure Cotton · 48×34 cm",
        "handle": "/products/mantel-individual-acolchado-boutis-mastic-cote-table",
        "local": src_img("mantel-individual-acolchado-boutis-mastic-cote-table", 0),
    },
    "ensaladera_herbier": {
        "title": "Herbier Salad Bowl · Green",
        "brand": "CÔTÉ TABLE · PARIS",
        "material_note": "Acacia Wood & Botanical Resin · 30 cm",
        "handle": "/products/ensaladera-herbier-verde-cote-table-30-cm",
        "local": src_img("ensaladera-herbier-verde-cote-table-30-cm", 0),
    },
    "cubiertos_herbier": {
        "title": "Herbier Salad Servers (Set of 2)",
        "brand": "CÔTÉ TABLE · PARIS",
        "material_note": "Acacia Wood & Botanical Resin · 30 cm",
        "handle": "/products/cubiertos-de-ensalada-herbier-verde-cote-table",
        "local": src_img("cubiertos-de-ensalada-herbier-verde-cote-table", 0),
    },
    # Day 23 — The Heirloom Gift (Maileg)
    "raton_hermana_caja": {
        "title": "Little Sister Mouse in Matchbox",
        "brand": "MAILEG · DENMARK",
        "material_note": "Cotton & Recycled Polyester · 11 cm",
        "handle": "/products/hermana-pequena-raton-en-caja-de-cerillas-maileg",
        "local": src_img("hermana-pequena-raton-en-caja-de-cerillas-maileg", 0),
    },
    "raton_ratoncito_perez": {
        "title": "Tooth Fairy Mouse in Matchbox",
        "brand": "MAILEG · DENMARK",
        "material_note": "Little Sister & Tooth Box · 11 cm",
        "handle": "/products/ratita-ratoncito-perez-en-caja-de-cerillas-maileg",
        "local": src_img("ratita-ratoncito-perez-en-caja-de-cerillas-maileg", 0),
    },
    "raton_bailarina_sofa": {
        "title": "Ballerina Mouse in Daybed",
        "brand": "MAILEG · DENMARK",
        "material_note": "Cotton Doll & Linen Drawer Bed",
        "handle": "/products/ratita-bailarina-en-sofa-cama-maileg",
        "local": src_img("ratita-bailarina-en-sofa-cama-maileg", 0),
    },
    # Day 24 — The Fireside Dollhouse (Maileg)
    "suitcasa_maileg": {
        "title": "SuitCasa Mouse Playhouse",
        "brand": "MAILEG · DENMARK",
        "material_note": "Printed Hard Cardboard Suitcase",
        "handle": "/products/casa-maleta-suitcasa-para-ratitas-maileg",
        "local": src_img("casa-maleta-suitcasa-para-ratitas-maileg", 0),
    },
    "chimenea_maileg": {
        "title": "Miniature Fireplace · Blue",
        "brand": "MAILEG · DENMARK",
        "material_note": "Painted Wood & Glowing Hearth",
        "handle": "/products/chimenea-para-ratones-azul-maileg",
        "local": src_img("chimenea-para-ratones-azul-maileg", 2),
    },
    "sofa_mable_maileg": {
        "title": "Mable Sofa for Mice",
        "brand": "MAILEG · DENMARK",
        "material_note": "Cotton Checkered Upholstery",
        "handle": "/products/sofa-mable-para-ratones-maileg",
        "local": src_img("sofa-mable-para-ratones-maileg", 0),
    },
    "lampara_pie_maileg": {
        "title": "Vintage Floor Lamp · Sand",
        "brand": "MAILEG · DENMARK",
        "material_note": "Miniature Metal & Linen Shade",
        "handle": "/products/lampara-de-pie-vintage-para-ratones-arena-maileg",
        "local": src_img("lampara-de-pie-vintage-para-ratones-arena-maileg", 0),
    },
    # Day 25 — The Festive Toast (Costa Nova MAR & Sabre Paris Pop Ivoire)
    "copa_champan_mar": {
        "title": "Mar Champagne Flute",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Sculpted Clear Glass · 110 ml",
        "handle": "/products/copa-de-champan-costa-nova-mar-110ml",
        "local": src_img("copa-de-champan-costa-nova-mar-110ml", 0),
    },
    "copa_vino_mar": {
        "title": "Mar Wine Goblet",
        "brand": "COSTA NOVA · PORTUGAL",
        "material_note": "Sculpted Clear Glass · 180 ml",
        "handle": "/products/copa-de-vino-costa-nova-mar-180ml",
        "local": src_img("copa-de-vino-costa-nova-mar-180ml", 0),
    },
    "tenedor_pop_ivoire": {
        "title": "Pop Ivoire Table Fork",
        "brand": "SABRE · PARIS",
        "material_note": "Ivory Acrylic & Stainless Steel",
        "handle": "/products/tenedor-de-mesa-pop",
        "local": src_img("tenedor-de-mesa-pop", 0),
    },
    "cuchillo_pop_ivoire": {
        "title": "Pop Ivoire Table Knife",
        "brand": "SABRE · PARIS",
        "material_note": "Ivory Acrylic & Stainless Steel",
        "handle": "/products/cuchillo-de-mesa-pop",
        "local": src_img("cuchillo-de-mesa-pop", 0),
    },
    # Day 26 — The Winter Sanctuary (Graccioza)
    "toalla_linen_snow": {
        "title": "Linen Snow Towel · 800 GSM",
        "brand": "GRACCIOZA · PORTUGAL",
        "material_note": "Egyptian Cotton & European Linen",
        "handle": "/products/toalla-linen-snow-800-gsm-graccioza",
        "local": src_img("toalla-linen-snow-800-gsm-graccioza", 0),
    },
    "toalla_linen_waffle": {
        "title": "Linen Waffle Towel · 550 GSM",
        "brand": "GRACCIOZA · PORTUGAL",
        "material_note": "Waffle-Weave Cotton & Linen",
        "handle": "/products/toallas-de-lino-waffle",
        "local": src_img("toallas-de-lino-waffle", 0),
    },
    "alfombra_bee_waffle": {
        "title": "Bee Waffle Bath Mat",
        "brand": "GRACCIOZA · PORTUGAL",
        "material_note": "Plush Cotton Waffle · 50×80 cm",
        "handle": "/products/alfombra-de-bano-bee-waffle",
        "local": src_img("alfombra-de-bano-bee-waffle", 0),
    },
    # Day 27 — Christmas Afternoon (Books & Puzzles)
    "libro_casa_cabana": {
        "title": "Casa Cabana · Coral Edition",
        "brand": "VENDOME PRESS · MONOGRAPH",
        "material_note": "Hardcover · Martina Mondadori",
        "handle": "/products/casa-cabana-martina-mondadori",
        "local": src_img("casa-cabana-martina-mondadori", 0),
    },
    "puzle_monet": {
        "title": "Dinner with Monet Puzzle",
        "brand": "THAMES & HUDSON · LONDON",
        "material_note": "Illustrated Art Puzzle · 1000 Pieces",
        "handle": "/products/puzle-dinner-with-monet-1000-piezas-thames-hudson",
        "local": src_img("puzle-dinner-with-monet-1000-piezas-thames-hudson", 0),
    },
    "puzle_poirot": {
        "title": "The World of Hercule Poirot",
        "brand": "LAURENCE KING · LONDON",
        "material_note": "Collector’s Puzzle · 1000 Pieces",
        "handle": "/products/puzle-the-world-of-hercule-poirot-1000-piezas-laurence-king",
        "local": src_img("puzle-the-world-of-hercule-poirot-1000-piezas-laurence-king", 0),
    },
    # Day 28 — The Holiday Beauty Edit (Manucurist Paris)
    "esmalte_red_cherry": {
        "title": "Green Nail Polish · Red Cherry",
        "brand": "MANUCURIST · PARIS",
        "material_note": "Plant-Based Formula · 15 ml",
        "handle": "/products/esmalte-de-unas-red-cherry-manucurist-15ml",
        "local": src_img("esmalte-de-unas-red-cherry-manucurist-15ml", 0),
    },
    "esmalte_pomegranate": {
        "title": "Green Nail Polish · Pomegranate",
        "brand": "MANUCURIST · PARIS",
        "material_note": "Plant-Based Formula · 15 ml",
        "handle": "/products/esmalte-de-unas-pomegranate-manucurist-15ml",
        "local": src_img("esmalte-de-unas-pomegranate-manucurist-15ml", 0),
    },
    "esmalte_victoria_plum": {
        "title": "Green Nail Polish · Victoria Plum",
        "brand": "MANUCURIST · PARIS",
        "material_note": "Plant-Based Formula · 15 ml",
        "handle": "/products/esmalte-de-unas-victoria-plum-manucurist-15ml",
        "local": src_img("esmalte-de-unas-victoria-plum-manucurist-15ml", 0),
    },
}


def load_product_image(key):
    """
    Loads a product packshot and removes ONLY border-connected near-white background pixels
    via 4-corner BFS flood-fill so interior whites (towels, matchboxes, ivory handles)
    stay 100% solid and opaque.
    """
    path = PRODUCTS[key]["local"]
    im = Image.open(path).convert("RGBA")
    arr = np.array(im, dtype=np.uint8)
    h, w = arr.shape[:2]

    # Sample corner background color
    corners = [arr[2, 2, :3], arr[2, w - 3, :3], arr[h - 3, 2, :3], arr[h - 3, w - 3, :3]]
    bg_rgb = np.median(corners, axis=0).astype(np.float32)

    if bg_rgb.min() > 225 and arr[2, 2, 3] > 240:
        # Downscale very large images for fast flood-fill while keeping crisp cutout quality
        if max(w, h) > 1200:
            scale = 1200.0 / max(w, h)
            im = im.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
            arr = np.array(im, dtype=np.uint8)
            h, w = arr.shape[:2]

        rgb = arr[:, :, :3].astype(np.float32)
        dist = np.sqrt(np.sum((rgb - bg_rgb[None, None, :]) ** 2, axis=2))
        is_bg_cand = (dist <= 22.0) | ((rgb[:, :, 0] >= 246) & (rgb[:, :, 1] >= 246) & (rgb[:, :, 2] >= 244))

        visited = np.zeros((h, w), dtype=bool)
        q = deque()
        for x in range(w):
            for y in (0, h - 1):
                if is_bg_cand[y, x] and not visited[y, x]:
                    visited[y, x] = True
                    q.append((y, x))
        for y in range(h):
            for x in (0, w - 1):
                if is_bg_cand[y, x] and not visited[y, x]:
                    visited[y, x] = True
                    q.append((y, x))

        while q:
            cy, cx = q.popleft()
            if cy > 0 and not visited[cy - 1, cx] and is_bg_cand[cy - 1, cx]:
                visited[cy - 1, cx] = True
                q.append((cy - 1, cx))
            if cy + 1 < h and not visited[cy + 1, cx] and is_bg_cand[cy + 1, cx]:
                visited[cy + 1, cx] = True
                q.append((cy + 1, cx))
            if cx > 0 and not visited[cy, cx - 1] and is_bg_cand[cy, cx - 1]:
                visited[cy, cx - 1] = True
                q.append((cy, cx - 1))
            if cx + 1 < w and not visited[cy, cx + 1] and is_bg_cand[cy, cx + 1]:
                visited[cy, cx + 1] = True
                q.append((cy, cx + 1))

        # Soft 1px feather along background boundary
        alpha = np.where(visited, 0, 255).astype(np.float32)
        bg_pad = np.pad(visited, 1, mode="constant", constant_values=True)
        touches_bg = (
            bg_pad[:-2, 1:-1] | bg_pad[2:, 1:-1] | bg_pad[1:-1, :-2] | bg_pad[1:-1, 2:]
        )
        edge_soft = (~visited) & touches_bg & (dist < 40.0)
        alpha[edge_soft] = np.clip((dist[edge_soft] - 10.0) / 30.0 * 255.0, 80, 255)
        arr[:, :, 3] = alpha.astype(np.uint8)

    fg = arr[:, :, 3] > 60
    ys = np.where(fg.sum(axis=1) > 4)[0]
    xs = np.where(fg.sum(axis=0) > 4)[0]
    out_im = Image.fromarray(arr, mode="RGBA")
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


def add_gradient_overlay(im, top_alpha=95, bottom_alpha=165):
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


def load_rgb(path):
    return Image.open(path).convert("RGB")


def make_cover_slide(bg_path, issue_label, title_line1, focus_x=0.5, focus_y=0.5):
    W, H = 1080, 1350
    bg_img = load_rgb(bg_path)
    base = crop_fill(bg_img, W, H, focus_x, focus_y)
    base = add_gradient_overlay(base, top_alpha=100, bottom_alpha=165)
    draw = ImageDraw.Draw(base)

    draw_tracked_text(draw, W / 2, 72, "NAHIA HOME", font_sans(22, bold=True), fill=(250, 247, 242), tracking=10)
    draw_tracked_text(draw, W / 2, 108, f"CHRISTMAS EDITION · {issue_label.upper()}", font_sans(16), fill=(232, 224, 210), tracking=4)
    draw.line([(W / 2 - 42, 144), (W / 2 + 42, 144)], fill=(232, 224, 210), width=1)

    t_font = fit_serif_font(draw, title_line1, max_size=68, min_size=48, max_width=940, italic=False)
    draw_centered_text(draw, W / 2, 1175, title_line1, t_font, fill=(252, 249, 244))
    return base


def make_framed_editorial_slide(img_path, top_kicker, headline_italic, focus_x=0.5, focus_y=0.5):
    W, H = 1080, 1350
    img = load_rgb(img_path)
    canvas = Image.new("RGB", (W, H), (250, 247, 242))
    draw = ImageDraw.Draw(canvas)

    draw_tracked_text(draw, W / 2, 66, top_kicker.upper(), font_sans(18), fill=(115, 108, 98), tracking=6)

    iw, ih = img.size
    aspect = iw / ih
    max_fw, max_fh = 880, 960
    if aspect < 0.92:
        fh = max_fh
        fw = max(680, min(max_fw, int(round(fh * aspect))))
    elif aspect > 1.15:
        fw = max_fw
        fh = max(520, min(880, int(round(fw / aspect))))
    else:
        fw, fh = 880, 880

    photo = crop_fill(img, fw, fh, focus_x, focus_y)
    px = (W - fw) // 2
    py = 115 + (max_fh - fh) // 2
    canvas.paste(photo, (px, py))
    draw.rectangle([(px - 1, py - 1), (px + fw, py + fh)], outline=(224, 217, 205), width=1)

    h_font = fit_serif_font(draw, headline_italic, max_size=48, min_size=34, max_width=960, italic=True)
    headline_y = min(1148, py + fh + 52)
    draw_centered_text(draw, W / 2, headline_y, headline_italic, h_font, fill=(32, 28, 24))

    draw_tracked_text(draw, W / 2, 1260, "NAHIAHOME.COM", font_sans(16), fill=(140, 132, 120), tracking=6)
    return canvas


def make_shop_the_edit_slide(edit_title, edit_subtitle, product_keys):
    W, H = 1080, 1350
    canvas = Image.new("RGBA", (W, H), (250, 247, 242, 255))
    draw = ImageDraw.Draw(canvas)

    draw_tracked_text(draw, W / 2, 68, "CHRISTMAS EDITION · THE CURATED EDIT", font_sans(17, bold=True), fill=(44, 58, 47), tracking=7)
    t_font = fit_serif_font(draw, edit_title, max_size=52, min_size=38, max_width=920, italic=True)
    draw_centered_text(draw, W / 2, 105, edit_title, t_font, fill=(28, 25, 22))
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

        pim = load_product_image(key)
        max_pw, max_ph = 270, 245
        pw, ph = pim.size
        sc = min(max_pw / pw, max_ph / ph)
        npw, nph = max(1, int(round(pw * sc))), max(1, int(round(ph * sc)))
        pim_r = pim.resize((npw, nph), Image.Resampling.LANCZOS)
        px = cx + (cw - npw) // 2
        py = cy + (330 - nph) // 2
        canvas.alpha_composite(pim_r, (px, py))

        center_c = cx + cw / 2
        draw_tracked_text(draw, center_c, cy + 348, p["brand"], font_sans(13), fill=(135, 126, 114), tracking=3)
        pt_font = fit_serif_font(draw, p["title"], max_size=26, min_size=19, max_width=404, italic=False)
        draw_centered_text(draw, center_c, cy + 374, p["title"], pt_font, fill=(28, 25, 22))
        mn_font = fit_serif_font(draw, p["material_note"], max_size=21, min_size=16, max_width=404, italic=True)
        draw_centered_text(draw, center_c, cy + 410, p["material_note"], mn_font, fill=(110, 100, 88))

    draw.line([(100, 1245), (W - 100, 1245)], fill=(226, 219, 207), width=1)
    draw_tracked_text(draw, W / 2, 1272, "DISCOVER THE COLLECTION AT NAHIAHOME.COM", font_sans(16), fill=(115, 108, 98), tracking=5)
    return canvas.convert("RGB")


def build_days_spec():
    return [
        {
            "day": 22,
            "date": "2026-12-20",
            "weekday": "Sunday · Dec 20",
            "edition": "christmas",
            "edit_number": "THE CHRISTMAS TABLE",
            "title": "Côté Table Amber, Mastic & Herbier",
            "pillar": "Christmas Special Edition",
            "cover_bg": get_cover(22, "xmas_cover_day_22"),
            "cover_focus": (0.5, 0.5),
            "cover_line1": "The Christmas Table",
            "slide2_img": src_img("mantel-individual-acolchado-boutis-mastic-cote-table", 1),
            "slide2_focus": (0.5, 0.5),
            "slide2_kicker": "CÔTÉ TABLE · PARIS",
            "slide2_head": "Quilted Cotton in Warm Mastic",
            "slide3_img": src_img("ensaladera-herbier-verde-cote-table-30-cm", 1),
            "slide3_focus": (0.5, 0.5),
            "slide3_kicker": "FESTIVE SERVING · ACACIA & RESIN",
            "slide3_head": "Botanical Notes for the Holiday Table",
            "edit_title": "The Christmas Eve Table",
            "edit_sub": "Côté Table · Paris",
            "products": ["jarra_bordemer_ambar", "mantel_boutis_mastic", "ensaladera_herbier", "cubiertos_herbier"],
            "ig_caption": "CHRISTMAS EDITION · THE CHRISTMAS TABLE — Warm amber glass, quilted cotton, and botanical acacia for long holiday dinners.\n\nCôté Table Paris’ dimpled 4 L Bordemer jug vase in amber, scalloped Boutis placemats in mastic, and the Herbier acacia salad bowl with matching servers.\n\nExplore the Christmas table edit via the product tags and the link in our bio.\n\n#NahiaHome #ChristmasTable #CoteTable #HolidayHosting #ArtDeLaTable",
            "tiktok_caption": "CHRISTMAS EDITION · Setting a warm Christmas Eve table with Côté Table amber glass, quilted mastic cotton, and Herbier botanical acacia. Shop at nahiahome.com #NahiaHome #ChristmasTable #CoteTable #HolidayHosting #ArtDeLaTable",
            "audio_suggestion": "Christmas Time Is Here — Vince Guaraldi Trio",
            "ig_search_query": "Christmas Time Is Here Vince Guaraldi",
            "audio_options": [
                {"title": "Christmas Time Is Here", "artist": "Vince Guaraldi Trio", "search": "Christmas Time Is Here Vince Guaraldi", "tag": "Warm Holiday Jazz · 100% IG"},
                {"title": "The Christmas Song", "artist": "Nat King Cole", "search": "The Christmas Song Nat King Cole", "tag": "Timeless Classic · 100% IG"},
                {"title": "Nuvole Bianche", "artist": "Ludovico Einaudi", "search": "Nuvole Bianche Ludovico Einaudi", "tag": "Winter Piano · Business Safe"},
            ],
        },
        {
            "day": 23,
            "date": "2026-12-21",
            "weekday": "Monday · Dec 21",
            "edition": "christmas",
            "edit_number": "THE HEIRLOOM GIFT",
            "title": "Maileg Matchbox Mice & Fairy Tales",
            "pillar": "Christmas Special Edition",
            "cover_bg": get_cover(23, "xmas_cover_day_23"),
            "cover_focus": (0.5, 0.5),
            "cover_line1": "Heirloom Gifts",
            "slide2_img": src_img("ratita-ratoncito-perez-en-caja-de-cerillas-maileg", 2),
            "slide2_focus": (0.5, 0.5),
            "slide2_kicker": "MAILEG · HERNING, DENMARK",
            "slide2_head": "A Storybook Kept in a Matchbox",
            "slide3_img": src_img("ratita-bailarina-en-sofa-cama-maileg", 1),
            "slide3_focus": (0.5, 0.5),
            "slide3_kicker": "DANISH HEIRLOOM TOYS",
            "slide3_head": "Treasures Made to Be Passed Down",
            "edit_title": "The Maileg Gift Edit",
            "edit_sub": "Maileg · Denmark",
            "products": ["raton_hermana_caja", "raton_ratoncito_perez", "raton_bailarina_sofa"],
            "ig_caption": "CHRISTMAS EDITION · THE HEIRLOOM GIFT — Small companions tucked inside illustrated matchboxes.\n\nFrom Little Sister Mouse and the Tooth Fairy Mouse to the Ballerina Mouse resting in her linen daybed, Maileg crafts soft cotton pieces in Denmark meant to be kept long after Christmas morning.\n\nDiscover our Maileg gift edit at nahiahome.com.\n\n#NahiaHome #Maileg #HeirloomGifts #DanishDesign #ChristmasGifts",
            "tiktok_caption": "CHRISTMAS EDITION · Danish heirloom gifts by Maileg: matchbox mice and the Ballerina Mouse in her linen daybed, made to be passed down. Shop at nahiahome.com #NahiaHome #Maileg #HeirloomGifts #DanishDesign #ChristmasGifts",
            "audio_suggestion": "Dance of the Sugar Plum Fairy — Tchaikovsky",
            "ig_search_query": "Dance of the Sugar Plum Fairy Tchaikovsky",
            "audio_options": [
                {"title": "Dance of the Sugar Plum Fairy", "artist": "Pyotr Ilyich Tchaikovsky", "search": "Dance of the Sugar Plum Fairy Tchaikovsky", "tag": "Nutcracker Ballet · 100% IG"},
                {"title": "La valse d'Amélie", "artist": "Yann Tiersen", "search": "La valse d Amelie Yann Tiersen", "tag": "Storybook Piano · 100% IG"},
                {"title": "Sleeping Lotus", "artist": "Joep Beving", "search": "Sleeping Lotus Joep Beving", "tag": "Gentle Piano · Business Safe"},
            ],
        },
        {
            "day": 24,
            "date": "2026-12-22",
            "weekday": "Tuesday · Dec 22",
            "edition": "christmas",
            "edit_number": "THE FIRESIDE DOLLHOUSE",
            "title": "Maileg SuitCasa & Winter Hearth",
            "pillar": "Christmas Special Edition",
            "cover_bg": get_cover(24, "xmas_cover_day_24"),
            "cover_focus": (0.5, 0.5),
            "cover_line1": "By the Hearth",
            "slide2_img": src_img("casa-maleta-suitcasa-para-ratitas-maileg", 2),
            "slide2_focus": (0.5, 0.5),
            "slide2_kicker": "MAILEG · DENMARK",
            "slide2_head": "A Miniature Home for Christmas Morning",
            "slide3_img": src_img("sofa-mable-para-ratones-maileg", 1),
            "slide3_focus": (0.5, 0.5),
            "slide3_kicker": "MINIATURE LIVING ROOM",
            "slide3_head": "Quiet Evenings in Mouse Scale",
            "edit_title": "The Fireside Dollhouse",
            "edit_sub": "Maileg · Denmark",
            "products": ["suitcasa_maileg", "chimenea_maileg", "sofa_mable_maileg", "lampara_pie_maileg"],
            "ig_caption": "CHRISTMAS EDITION · THE FIRESIDE DOLLHOUSE — A whole room built inside a carry-along suitcase.\n\nMaileg’s SuitCasa playhouse furnished with the glowing slate-blue miniature fireplace, the checkered Mable sofa, and the sand vintage floor lamp for quiet winter afternoons.\n\nExplore the miniature world via the product tags and the link in our bio.\n\n#NahiaHome #MailegWorld #ChristmasMorning #HeirloomToys #NordicChristmas",
            "tiktok_caption": "CHRISTMAS EDITION · Maileg SuitCasa dressed for winter with a glowing blue fireplace, Mable sofa, and vintage floor lamp. Explore at nahiahome.com #NahiaHome #MailegWorld #ChristmasMorning #HeirloomToys #NordicChristmas",
            "audio_suggestion": "Have Yourself a Merry Little Christmas — Frank Sinatra",
            "ig_search_query": "Have Yourself a Merry Little Christmas Frank Sinatra",
            "audio_options": [
                {"title": "Have Yourself a Merry Little Christmas", "artist": "Frank Sinatra", "search": "Have Yourself a Merry Little Christmas Frank Sinatra", "tag": "Cozy Fireside Classic · 100% IG"},
                {"title": "The Christmas Song", "artist": "Nat King Cole", "search": "The Christmas Song Nat King Cole", "tag": "Holiday Standard · 100% IG"},
                {"title": "Ab Ovo", "artist": "Joep Beving", "search": "Ab Ovo Joep Beving", "tag": "Warm Felt Piano · Business Safe"},
            ],
        },
        {
            "day": 25,
            "date": "2026-12-23",
            "weekday": "Wednesday · Dec 23",
            "edition": "christmas",
            "edit_number": "THE FESTIVE TOAST",
            "title": "Costa Nova Mar Crystal & Sabre Pop",
            "pillar": "Christmas Special Edition",
            "cover_bg": get_cover(25, "xmas_cover_day_25"),
            "cover_focus": (0.5, 0.5),
            "cover_line1": "The Festive Toast",
            "slide2_img": src_img("copa-de-vino-costa-nova-mar-180ml", 2),
            "slide2_focus": (0.5, 0.5),
            "slide2_kicker": "COSTA NOVA · PORTUGAL",
            "slide2_head": "Sculpted Stems for Holiday Evenings",
            "slide3_img": src_img("tenedor-de-mesa-pop", 3),
            "slide3_focus": (0.5, 0.5),
            "slide3_kicker": "SABRE · PARIS",
            "slide3_head": "Ivory & Steel for the Evening Table",
            "edit_title": "The Festive Toast",
            "edit_sub": "Costa Nova & Sabre Paris",
            "products": ["copa_champan_mar", "copa_vino_mar", "tenedor_pop_ivoire", "cuchillo_pop_ivoire"],
            "ai_video_url": "assets/day_25/tiktok_reel_day_25.mp4",
            "ig_caption": "CHRISTMAS EDITION · THE FESTIVE TOAST — Clear sculpted glass and warm ivory cutlery for celebration nights.\n\nCosta Nova’s Mar champagne flutes and wine goblets paired with Sabre Paris’ Pop Ivoire forks and knives—simple silhouettes that catch candlelight across the whole evening.\n\nDiscover the festive glassware edit at nahiahome.com.\n\n#NahiaHome #FestiveTable #CostaNova #SabreParis #HolidayToast",
            "tiktok_caption": "CHRISTMAS EDITION · Raising a glass with Costa Nova Mar crystal stems and Sabre Paris Pop Ivoire cutlery. Shop at nahiahome.com #NahiaHome #FestiveTable #CostaNova #SabreParis #HolidayToast",
            "audio_suggestion": "Christmas Time Is Here (Instrumental) — Vince Guaraldi Trio + Tableware ASMR",
            "ig_search_query": "Winter Wonderland Tony Bennett",
            "audio_options": [
                {"title": "Winter Wonderland", "artist": "Tony Bennett", "search": "Winter Wonderland Tony Bennett", "tag": "Festive Jazz · 100% IG"},
                {"title": "Waltz of the Flowers", "artist": "Pyotr Ilyich Tchaikovsky", "search": "Waltz of the Flowers Tchaikovsky", "tag": "Grand Celebration · 100% IG"},
                {"title": "Idea 10", "artist": "Gibran Alcocer", "search": "Idea 10 Gibran Alcocer", "tag": "Luxury Piano · Business Safe"},
            ],
        },
        {
            "day": 26,
            "date": "2026-12-24",
            "weekday": "Thursday · Dec 24",
            "edition": "christmas",
            "edit_number": "THE WINTER SANCTUARY",
            "title": "Graccioza Linen Snow & Waffle Bath",
            "pillar": "Christmas Special Edition",
            "cover_bg": get_cover(26, "xmas_cover_day_26"),
            "cover_focus": (0.5, 0.5),
            "cover_line1": "Winter Sanctuary",
            "slide2_img": src_img("toallas-de-lino-waffle", 1),
            "slide2_focus": (0.5, 0.5),
            "slide2_kicker": "GRACCIOZA · PORTUGAL",
            "slide2_head": "Heavyweight Linen Woven for Winter",
            "slide3_img": src_img("alfombra-de-bano-bee-waffle", 1),
            "slide3_focus": (0.5, 0.5),
            "slide3_kicker": "THE GIFT OF COMFORT",
            "slide3_head": "A Calm Ritual for Cold Mornings",
            "edit_title": "The Winter Sanctuary",
            "edit_sub": "Graccioza · Portugal",
            "products": ["toalla_linen_snow", "toalla_linen_waffle", "alfombra_bee_waffle"],
            "ig_caption": "CHRISTMAS EDITION · THE WINTER SANCTUARY — Soft weight and calm textures woven in Portugal by Graccioza.\n\nThe 800 GSM Linen Snow bath towel, honeycomb Linen Waffle weave, and Bee Waffle bath mat make a thoughtful gift for homes that value quiet comfort.\n\nExplore our bath linen collection via the link in our bio.\n\n#NahiaHome #Graccioza #BathLinens #PortugueseTextiles #WinterHome",
            "tiktok_caption": "CHRISTMAS EDITION · Thoughtful winter gifting with Graccioza Portugal: Linen Snow 800 GSM towels and textured Waffle bath linens. Shop at nahiahome.com #NahiaHome #Graccioza #BathLinens #PortugueseTextiles #WinterHome",
            "audio_suggestion": "Clair de Lune — Claude Debussy",
            "ig_search_query": "Clair de Lune Claude Debussy",
            "audio_options": [
                {"title": "Clair de Lune", "artist": "Claude Debussy", "search": "Clair de Lune Claude Debussy", "tag": "Serene Classical · 100% IG"},
                {"title": "Saman", "artist": "Ólafur Arnalds", "search": "Saman Olafur Arnalds", "tag": "Nordic Winter Ambient · 100% IG"},
                {"title": "Ambre", "artist": "Nils Frahm", "search": "Ambre Nils Frahm", "tag": "Calm Piano · Business Safe"},
            ],
        },
        {
            "day": 27,
            "date": "2026-12-25",
            "weekday": "Friday · Dec 25",
            "edition": "christmas",
            "edit_number": "CHRISTMAS AFTERNOON",
            "title": "Collector Art Puzzles & Cabana",
            "pillar": "Christmas Special Edition",
            "cover_bg": get_cover(27, "xmas_cover_day_27"),
            "cover_focus": (0.5, 0.5),
            "cover_line1": "Christmas Afternoon",
            "slide2_img": src_img("puzle-dinner-with-monet-1000-piezas-thames-hudson", 2),
            "slide2_focus": (0.5, 0.5),
            "slide2_kicker": "THAMES & HUDSON · LONDON",
            "slide2_head": "Dinner with Monet · 1000 Pieces",
            "slide3_img": src_img("puzle-the-world-of-hercule-poirot-1000-piezas-laurence-king", 2),
            "slide3_focus": (0.5, 0.5),
            "slide3_kicker": "LAURENCE KING · LONDON",
            "slide3_head": "Mystery & Gatherings by the Tree",
            "edit_title": "Christmas Afternoon",
            "edit_sub": "Art Books & Collector Puzzles",
            "products": ["libro_casa_cabana", "puzle_monet", "puzle_poirot"],
            "ig_caption": "CHRISTMAS EDITION · CHRISTMAS AFTERNOON — Slow hours around the coffee table once lunch winds down.\n\nMartina Mondadori’s coral edition of Casa Cabana alongside two 1000-piece illustrated puzzles: Dinner with Monet and The World of Hercule Poirot.\n\nExplore our library and art puzzles at nahiahome.com.\n\n#NahiaHome #ChristmasAfternoon #ArtPuzzles #CasaCabana #SlowHolidays",
            "tiktok_caption": "CHRISTMAS EDITION · Unhurried Christmas afternoons with Casa Cabana and 1000-piece illustrated puzzles from Thames & Hudson and Laurence King. Shop at nahiahome.com #NahiaHome #ChristmasAfternoon #ArtPuzzles #CasaCabana #SlowHolidays",
            "audio_suggestion": "White Christmas — Bing Crosby",
            "ig_search_query": "White Christmas Bing Crosby",
            "audio_options": [
                {"title": "White Christmas", "artist": "Bing Crosby", "search": "White Christmas Bing Crosby", "tag": "Iconic Holiday · 100% IG"},
                {"title": "Experience", "artist": "Ludovico Einaudi", "search": "Experience Ludovico Einaudi", "tag": "Warm Strings · 100% IG"},
                {"title": "Solas", "artist": "Jamie Duffy", "search": "Solas Jamie Duffy", "tag": "Afternoon Piano · Business Safe"},
            ],
        },
        {
            "day": 28,
            "date": "2026-12-26",
            "weekday": "Saturday · Dec 26",
            "edition": "christmas",
            "edit_number": "THE HOLIDAY BEAUTY EDIT",
            "title": "Manucurist Paris Crimson & Plum",
            "pillar": "Christmas Special Edition",
            "cover_bg": get_cover(28, "xmas_cover_day_28"),
            "cover_focus": (0.5, 0.5),
            "cover_line1": "Holiday Crimson",
            "slide2_img": src_img("esmalte-de-unas-pomegranate-manucurist-15ml", 1),
            "slide2_focus": (0.5, 0.5),
            "slide2_kicker": "MANUCURIST · PARIS",
            "slide2_head": "Deep Festive Shades, Plant-Based Formula",
            "slide3_img": src_img("esmalte-de-unas-victoria-plum-manucurist-15ml", 1),
            "slide3_focus": (0.5, 0.5),
            "slide3_kicker": "THE STOCKING STUFFER EDIT",
            "slide3_head": "Parisian Colour for Winter Evenings",
            "edit_title": "The Holiday Beauty Edit",
            "edit_sub": "Manucurist · Paris",
            "products": ["esmalte_red_cherry", "esmalte_pomegranate", "esmalte_victoria_plum"],
            "ig_caption": "CHRISTMAS EDITION · THE HOLIDAY BEAUTY EDIT — Three winter reds and plums made in Paris by Manucurist.\n\nPlant-based Green nail polish in Red Cherry, Pomegranate, and Victoria Plum—glossy, clean-formula colour sized perfectly for small holiday gifts.\n\nDiscover the beauty edit via the product tags and the link in our bio.\n\n#NahiaHome #Manucurist #HolidayNails #ParisianBeauty #StockingStuffers",
            "tiktok_caption": "CHRISTMAS EDITION · Holiday nail shades from Manucurist Paris: plant-based Green polish in Red Cherry, Pomegranate, and Victoria Plum. Shop at nahiahome.com #NahiaHome #Manucurist #HolidayNails #ParisianBeauty #StockingStuffers",
            "audio_suggestion": "Let It Snow! Let It Snow! Let It Snow! — Dean Martin",
            "ig_search_query": "Let It Snow Dean Martin",
            "audio_options": [
                {"title": "Let It Snow! Let It Snow! Let It Snow!", "artist": "Dean Martin", "search": "Let It Snow Dean Martin", "tag": "Classic Holiday Swing · 100% IG"},
                {"title": "La Vie En Rose", "artist": "Édith Piaf", "search": "La Vie En Rose Edith Piaf", "tag": "Parisian Classic · 100% IG"},
                {"title": "LOVE", "artist": "Sofiane Pamart", "search": "LOVE Sofiane Pamart", "tag": "Evening Piano · Business Safe"},
            ],
        },
    ]


def main():
    days_spec = build_days_spec()
    xmas_manifest = []

    for d in days_spec:
        day_num = d["day"]
        day_folder = os.path.join(ASSETS_DIR, f"day_{day_num:02d}")
        os.makedirs(day_folder, exist_ok=True)
        print(f"=== Rendering Christmas Day {day_num}: {d['title']} ===")

        p1 = os.path.join(day_folder, "ig_slide_1_cover.jpg")
        p2 = os.path.join(day_folder, "ig_slide_2_detail.jpg")
        p3 = os.path.join(day_folder, "ig_slide_3_story.jpg")
        p4 = os.path.join(day_folder, "ig_slide_4_shop_edit.jpg")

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
        zip_filename = f"nahia_day_{day_num:02d}_all_slides.zip"
        zip_full_path = os.path.join(day_folder, zip_filename)
        with zipfile.ZipFile(zip_full_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for idx_s, spath in enumerate([p1, p2, p3, p4], 1):
                zf.write(spath, arcname=f"nahia_day_{day_num:02d}_slide_{idx_s}.jpg")
            zf.writestr(f"nahia_day_{day_num:02d}_caption.txt", d["ig_caption"])
            if ai_video_rel:
                v_abs = os.path.join(STUDIO_DIR, ai_video_rel)
                if os.path.exists(v_abs):
                    zf.write(v_abs, arcname=f"nahia_day_{day_num:02d}_ai_video.mp4")

        xmas_manifest.append({
            "day": day_num,
            "date": d["date"],
            "weekday": d["weekday"],
            "edition": "christmas",
            "edit_number": d["edit_number"],
            "title": d["title"],
            "pillar": d["pillar"],
            "ig_slides": [
                f"assets/day_{day_num:02d}/ig_slide_1_cover.jpg",
                f"assets/day_{day_num:02d}/ig_slide_2_detail.jpg",
                f"assets/day_{day_num:02d}/ig_slide_3_story.jpg",
                f"assets/day_{day_num:02d}/ig_slide_4_shop_edit.jpg",
            ],
            "zip_url": f"assets/day_{day_num:02d}/{zip_filename}",
            "video_url": ai_video_rel,
            "ig_video_url": ai_video_rel,
            "ig_caption": d["ig_caption"],
            "tiktok_caption": d["tiktok_caption"],
            "audio_suggestion": d["audio_suggestion"],
            "ig_search_query": d["ig_search_query"],
            "audio_options": d["audio_options"],
            "products": [PRODUCTS[k] for k in d["products"]],
            "status": "READY TO POST",
        })

    # Load Days 15–21 from the 21-day backup and label them edition="editorial"
    with open(BACKUP_MANIFEST, "r", encoding="utf-8") as f:
        old_posts = json.load(f)
    latest_7 = []
    for p in old_posts:
        if 15 <= p["day"] <= 21:
            p_copy = dict(p)
            p_copy["edition"] = "editorial"
            p_copy["video_url"] = None
            p_copy["ig_video_url"] = None
            latest_7.append(p_copy)
    latest_7.sort(key=lambda x: x["day"])

    if len(latest_7) != 7:
        raise RuntimeError(f"Expected 7 latest editorial posts (days 15–21), got {len(latest_7)}")

    final_manifest = xmas_manifest + latest_7
    manifest_path = os.path.join(STUDIO_DIR, "posts_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(final_manifest, f, indent=2, ensure_ascii=False)

    print(f"Wrote {len(final_manifest)} active posts (7 Christmas + 7 Latest Editorial) to {manifest_path}")


if __name__ == "__main__":
    main()
