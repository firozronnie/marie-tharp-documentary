"""Build the 12 documentary plates (1152x2048 JPEG) from the verified real
photos in photos/. Every plate: paper background, framed real photo,
yellow label + arrow where needed, navy story band, white evidence card,
source credit at the bottom. No AI images, nothing invented.
Run: python3 plates.py  (writes plates/plate-01.jpg ... plate-12.jpg)
"""
import math
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, "photos")
OUT = os.path.join(HERE, "plates")
os.makedirs(OUT, exist_ok=True)

PAPER = (245, 241, 230)
NAVY = (27, 42, 74)
YELLOW = (255, 213, 0)
GREY = (85, 85, 85)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Wrap text to a max pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, lines, fnt, fill, leading=1.18):
    """Draw wrapped lines centered on cx, starting at y. Returns bottom y."""
    lh = int(fnt.size * leading)
    for ln in lines:
        w = draw.textlength(ln, font=fnt)
        draw.text((cx - w / 2, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def paper_base():
    base = Image.new("RGB", (1152, 2048), PAPER)
    noise = Image.effect_noise((1152, 2048), 9).convert("RGB")
    return Image.blend(base, noise, 0.035)


def frame_photo(plate, img, box, border=5):
    """Paste img (already sized to box w/h) with a navy frame + soft shadow."""
    x0, y0, w, h = box
    draw = ImageDraw.Draw(plate)
    draw.rectangle([x0 + 8, y0 + 10, x0 + w + 8, y0 + h + 10], fill=(200, 195, 180))
    plate.paste(img, (x0, y0))
    draw.rectangle([x0 - border, y0 - border, x0 + w + border, y0 + h + border],
                   outline=NAVY, width=border)


def fit_width(img, width):
    w, h = img.size
    return img.resize((width, int(h * width / w)), Image.LANCZOS)


def fit_height(img, height):
    w, h = img.size
    return img.resize((int(w * height / h), height), Image.LANCZOS)


def cover(img, box_w, box_h):
    """Cover-crop img into box_w x box_h (center)."""
    w, h = img.size
    scale = max(box_w / w, box_h / h)
    nw, nh = int(w * scale), int(h * scale)
    img = img.resize((nw, nh), Image.LANCZOS)
    x = (nw - box_w) // 2
    y = (nh - box_h) // 2
    return img.crop((x, y, x + box_w, y + box_h))


def crop_frac(img, x0, y0, x1, y1):
    w, h = img.size
    return img.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))


def draw_arrow(draw, x1, y1, x2, y2, width=10):
    """Yellow arrow with black underlay, from (x1,y1) to (x2,y2)."""
    ang = math.atan2(y2 - y1, x2 - x1)
    head = 34
    hx = x2 - head * math.cos(ang)
    hy = y2 - head * math.sin(ang)
    perp = ang + math.pi / 2
    hw = 15
    tip = (x2, y2)
    b1 = (hx + hw * math.cos(perp), hy + hw * math.sin(perp))
    b2 = (hx - hw * math.cos(perp), hy - hw * math.sin(perp))
    draw.line([(x1, y1), (hx, hy)], fill=BLACK, width=width + 6)
    draw.polygon([tip, b1, b2], fill=BLACK)
    draw.line([(x1, y1), (hx, hy)], fill=YELLOW, width=width)
    draw.polygon([tip,
                  (hx + (hw - 5) * math.cos(perp), hy + (hw - 5) * math.sin(perp)),
                  (hx - (hw - 5) * math.cos(perp), hy - (hw - 5) * math.sin(perp))],
                 fill=YELLOW)


def label_box(draw, x, y, w, h, lines, size=40):
    """Yellow label box with black bold text, lines = list of strings.
    Shrinks the font until the widest line fits inside the box."""
    fnt = font(BOLD, size)
    while size > 26 and max(draw.textlength(ln, font=fnt) for ln in lines) > w - 24:
        size -= 2
        fnt = font(BOLD, size)
    draw.rectangle([x, y, x + w, y + h], fill=YELLOW, outline=BLACK, width=3)
    lh = int(size * 1.15)
    ty = y + (h - lh * len(lines)) // 2
    for ln in lines:
        tw = draw.textlength(ln, font=fnt)
        draw.text((x + (w - tw) / 2, ty), ln, font=fnt, fill=BLACK)
        ty += lh


def story_band(draw, y, h, text, size=60):
    """Navy headline band with white bold text (wrapped, centered)."""
    draw.rectangle([48, y, 1104, y + h], fill=NAVY)
    fnt = font(BOLD, size)
    lines = wrap(draw, text, fnt, 1000)
    lh = int(size * 1.18)
    ty = y + (h - lh * len(lines)) // 2
    for ln in lines:
        tw = draw.textlength(ln, font=fnt)
        draw.text((576 - tw / 2, ty), ln, font=fnt, fill=WHITE)
        ty += lh


def evidence_card(draw, y, h, text, size=40):
    """White card, navy border, yellow left bar, navy text."""
    draw.rectangle([48, y, 1104, y + h], fill=WHITE, outline=NAVY, width=4)
    draw.rectangle([48, y, 66, y + h], fill=YELLOW)
    fnt = font(REG, size)
    lines = wrap(draw, text, fnt, 940)
    lh = int(size * 1.28)
    ty = y + (h - lh * len(lines)) // 2
    for ln in lines:
        draw.text((92, ty), ln, font=fnt, fill=NAVY)
        ty += lh


def source_credit(draw, y, text, size=26):
    fnt = font(REG, size)
    lines = wrap(draw, text, fnt, 1056)
    lh = int(size * 1.25)
    for ln in lines:
        tw = draw.textlength(ln, font=fnt)
        draw.text((576 - tw / 2, y), ln, font=fnt, fill=GREY)
        y += lh
    return y


def photo_plate(photo_path, box_w, box_h, fit="width", contrast=None, crop=None):
    """Load a photo, optional fractional crop, fit to box. Returns image."""
    img = Image.open(photo_path).convert("RGB")
    if crop:
        img = crop_frac(img, *crop)
    if fit == "width":
        img = fit_width(img, box_w)
    elif fit == "height":
        img = fit_height(img, box_h)
    elif fit == "cover":
        img = cover(img, box_w, box_h)
    if contrast:
        img = ImageEnhance.Contrast(img).enhance(contrast)
    return img


P = lambda name: os.path.join(PHOTOS, name)

# ---------------------------------------------------------------- S1: hook
def plate01():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    m = Image.open(P("atlantic-map-1957.jpg")).convert("RGB")
    full = fit_width(m, 1056)
    frame_photo(plate, full, (48, 48, 1056, full.height))
    # ridge detail panel: centre crop of the ridge
    detail = crop_frac(m, 0.50, 0.38, 0.72, 0.62)
    detail = fit_width(detail, 1056)
    frame_photo(plate, detail, (48, 640, 1056, detail.height))
    # label on the full map, arrow to the ridge (two lines so it fits)
    label_box(draw, 700, 78, 330, 130, ["MID-ATLANTIC", "RIDGE"], size=34)
    draw_arrow(draw, 760, 208, 690, 300)
    story_band(draw, 1220, 220, "THE OCEAN FLOOR HAS MOUNTAINS.")
    evidence_card(draw, 1480, 300, "A mountain chain runs down the middle of the Atlantic Ocean.")
    source_credit(draw, 1900, "Physiographic Diagram of the Atlantic — Heezen & Tharp, 1957")
    return plate


# ---------------------------------------------------------------- S2: Tharp
def plate02():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    img = photo_plate(P("tharp-conversing.jpg"), 1056, 1074)
    frame_photo(plate, img, (48, 48, 1056, img.height))
    # her face is at ~30% / 33% of the photo
    label_box(draw, 620, 90, 460, 120, ["MARIE THARP", "1920–2006"], size=40)
    draw_arrow(draw, 700, 210, 380, 395)
    story_band(draw, 1160, 220, "ONE WOMAN SAW THEM FIRST.")
    evidence_card(draw, 1420, 320, "Geologist and cartographer. Hired at Lamont Observatory, 1948.")
    source_credit(draw, 1900, "USNS Kane, 1968 — Lamont-Doherty, CC0")
    return plate


# ---------------------------------------------------------------- S3: the ship
def plate03():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    img = photo_plate(P("kane-ship.jpg"), 1056, 1086, contrast=1.15)
    frame_photo(plate, img, (48, 48, 1056, img.height))
    label_box(draw, 70, 80, 380, 84, ["USNS KANE, 1968"], size=36)
    story_band(draw, 1170, 220, "1952. WOMEN WERE BARRED FROM THE SHIPS.")
    evidence_card(draw, 1430, 320, "Heezen sailed on the Vema. Tharp stayed on land — and drew the maps.")
    source_credit(draw, 1900, "USNS Kane, Dakar, 1968 — CC0")
    return plate


# ---------------------------------------------------------------- S4: fathometer
def plate04():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    img = photo_plate(P("heezen-tharp-fathometer.jpg"), 1056, 1082)
    frame_photo(plate, img, (48, 48, 1056, img.height))
    label_box(draw, 600, 90, 480, 84, ["FATHOMETER RECORD"], size=36)
    # the record strip she holds: ~42% / 52% of the photo
    draw_arrow(draw, 700, 174, 495, 600)
    story_band(draw, 1170, 220, "SO SHE MAPPED IT FROM SOUNDINGS.")
    evidence_card(draw, 1430, 320, "Tens of thousands of echo soundings, plotted by hand.")
    source_credit(draw, 1900, "USNS Kane, 1968 — CC0")
    return plate


# ---------------------------------------------------------------- S5: drafting table
def plate05():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    img = photo_plate(P("tharp-drafting-table.jpg"), 1056, 1080)
    frame_photo(plate, img, (48, 48, 1056, img.height))
    label_box(draw, 70, 90, 400, 84, ["THE WALL MAPS"], size=36)
    # wall maps at ~72% / 40% of the photo
    draw_arrow(draw, 440, 140, 800, 470)
    story_band(draw, 1170, 220, "SIX PROFILES. ONE STRANGE VALLEY.")
    evidence_card(draw, 1430, 320, "Every profile had the same V-shaped dip down the middle.")
    source_credit(draw, 1900, "USNS Kane, 1968 — CC0")
    return plate


# ---------------------------------------------------------------- S6: ridge close-up
def plate06():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    m = Image.open(P("atlantic-map-1957.jpg")).convert("RGB")
    # crop stops above the title block (y 0.78) so no half-cut text shows
    crop = crop_frac(m, 0.45, 0.05, 0.75, 0.78)
    img = fit_height(crop, 1250)
    x0 = (1152 - img.width) // 2
    frame_photo(plate, img, (x0, 48, img.width, 1250))
    # yellow highlight polyline down the ridge (crop fractions -> plate px)
    pts = [(0.45, 0.0), (0.38, 0.31), (0.50, 0.55), (0.42, 0.80), (0.55, 0.98)]
    px = [(x0 + fx * img.width, 48 + fy * 1250) for fx, fy in pts]
    draw.line(px, fill=BLACK, width=18, joint="curve")
    draw.line(px, fill=YELLOW, width=10, joint="curve")
    label_box(draw, 640, 80, 380, 84, ["RIFT VALLEY"], size=40)
    draw_arrow(draw, 700, 164, 520, 470)
    story_band(draw, 1340, 220, "A RIFT VALLEY SPLIT THE RIDGE.")
    evidence_card(draw, 1600, 300, "The valley runs the whole length of the ridge.")
    source_credit(draw, 1980, "Heezen & Tharp, 1957")
    return plate


# ---------------------------------------------------------------- S7: "girl talk"
def plate07():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    img = Image.open(P("tharp-conversing.jpg")).convert("RGB")
    crop = crop_frac(img, 0.18, 0.20, 0.48, 0.50)
    img = fit_width(crop, 1056)
    frame_photo(plate, img, (48, 48, 1056, img.height))
    story_band(draw, 1170, 220, "“GIRL TALK,” HER BOSS SAID.")
    evidence_card(draw, 1430, 320, "Heezen dismissed the valley — 1952. She kept drawing.")
    source_credit(draw, 1900, "Columbia Magazine / Smithsonian")
    return plate


# ---------------------------------------------------------------- S8: proof — seismicity
def plate08():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    img = Image.open(P("seismicity-1920.jpg")).convert("RGB")
    crop = crop_frac(img, 0.27, 0.0, 0.73, 1.0)
    img = fit_width(crop, 1056)
    frame_photo(plate, img, (48, 48, 1056, img.height))
    label_box(draw, 90, 90, 900, 90, ["QUAKES FALL INSIDE THE VALLEY"], size=38)
    # red-dot ridge at ~58% of the original -> (0.58-0.27)/0.46 = 0.67 of crop
    draw_arrow(draw, 700, 180, 758, 560)
    story_band(draw, 1370, 220, "THEN THE EARTHQUAKES LINED UP.")
    evidence_card(draw, 1630, 300, "Earthquake epicentres line up inside her valley.")
    source_credit(draw, 1980, "Seismicity of the Earth 1960–1980 — Espinosa, Rinehart & Tharp, Library of Congress")
    return plate


# ---------------------------------------------------------------- S9: the title block
def plate09():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    m = Image.open(P("atlantic-map-1957.jpg")).convert("RGB")
    # wide enough to include the whole title block + legend (starts ~35%)
    title = crop_frac(m, 0.35, 0.76, 0.66, 0.96)
    title = fit_width(title, 1056)
    frame_photo(plate, title, (48, 48, 1056, title.height))
    # yellow label strip
    draw.rectangle([48, 470, 1104, 560], fill=YELLOW, outline=BLACK, width=3)
    fnt = font(BOLD, 44)
    t = "HER NAME IS ON THE MAP"
    draw.text((576 - draw.textlength(t, font=fnt) / 2, 488), t, font=fnt, fill=BLACK)
    full = fit_width(m, 1056)
    frame_photo(plate, full, (48, 600, 1056, full.height))
    evidence_card(draw, 1200, 300, "Published by the Geological Society of America, 1957.")
    # portrait inset bottom-left + caption
    inset = Image.open(P("tharp-portrait-crop.jpg")).convert("RGB")
    inset = fit_height(inset, 420)
    frame_photo(plate, inset, (48, 1540, inset.width, 420))
    fnt2 = font(BOLD, 46)
    draw.text((360, 1660), "MARIE THARP", font=fnt2, fill=NAVY)
    draw.text((360, 1730), "1920–2006", font=fnt2, fill=NAVY)
    source_credit(draw, 2000, "Heezen & Tharp, 1957 — Public domain")
    return plate


# ---------------------------------------------------------------- S10: world map
def plate10():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    img = Image.open(P("world-map-1977-1920.jpg")).convert("RGB")
    crop = crop_frac(img, 0.26, 0.0, 0.74, 1.0)
    img = fit_width(crop, 1056)
    frame_photo(plate, img, (48, 48, 1056, img.height))
    story_band(draw, 1370, 220, "40,000 MILES OF RIDGE. ONE PLANET.")
    evidence_card(draw, 1630, 300, "The ridge wraps the whole Earth.")
    source_credit(draw, 1980, "World Ocean Floor — Heezen & Tharp, 1977, Public domain")
    return plate


# ---------------------------------------------------------------- S11: verdict (plate = title + map strip; lines in Remotion)
def plate11():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    draw.rectangle([36, 36, 1116, 2012], outline=NAVY, width=4)
    fnt = font(BOLD, 84)
    t = "WHAT SHE PROVED"
    draw.text((576 - draw.textlength(t, font=fnt) / 2, 180), t, font=fnt, fill=NAVY)
    draw.rectangle([276, 320, 876, 332], fill=YELLOW)
    # world-map strip fills the bottom so the card is never bare paper
    img = Image.open(P("world-map-1977-1920.jpg")).convert("RGB")
    strip = crop_frac(img, 0.26, 0.30, 0.74, 0.70)
    strip = fit_width(strip, 1056)
    frame_photo(plate, strip, (48, 1250, 1056, strip.height))
    return plate


# ---------------------------------------------------------------- S12: credits (fully baked)
def plate12():
    plate = paper_base()
    draw = ImageDraw.Draw(plate)
    draw.rectangle([36, 36, 1116, 2012], outline=NAVY, width=4)
    fnt = font(BOLD, 72)
    t = "MARIE THARP"
    draw.text((576 - draw.textlength(t, font=fnt) / 2, 130), t, font=fnt, fill=NAVY)
    fnt2 = font(BOLD, 44)
    t2 = "1920–2006"
    draw.text((576 - draw.textlength(t2, font=fnt2) / 2, 230), t2, font=fnt2, fill=NAVY)
    img = Image.open(P("world-map-1977-1920.jpg")).convert("RGB")
    strip = crop_frac(img, 0.26, 0.30, 0.74, 0.70)
    strip = fit_width(strip, 1056)
    frame_photo(plate, strip, (48, 320, 1056, strip.height))
    y = 880
    fnt3 = font(BOLD, 36)
    draw.text((576 - draw.textlength("SOURCES", font=fnt3) / 2, y), "SOURCES", font=fnt3, fill=NAVY)
    y += 70
    fnt4 = font(REG, 26)
    sources = [
        "Photographs aboard USNS Kane, 1968 — Lamont-Doherty Earth Observatory, CC0",
        "Physiographic Diagram of the Atlantic Ocean — Heezen & Tharp, 1957 — Public domain",
        "World Ocean Floor — Heezen & Tharp, 1977 — Public domain",
        "Seismicity of the Earth 1960–1980 — Espinosa, Rinehart & Tharp — Library of Congress",
        "Painting of the World Ocean Floor map — Heinrich Berann, 1977 — CC0",
        "“Girl talk” — Columbia Magazine / Smithsonian",
        "Facts: Columbia Magazine, Smithsonian, National Geographic, GSA",
    ]
    for s in sources:
        for ln in wrap(draw, s, fnt4, 1000):
            draw.text((76, y), ln, font=fnt4, fill=GREY)
            y += 36
        y += 14
    # closing image: Berann's painting of the world ocean floor map
    berann = Image.open(P("berann-painting-1920.jpg")).convert("RGB")
    strip2 = crop_frac(berann, 0.30, 0.35, 0.70, 0.60)
    strip2 = fit_width(strip2, 1056)
    frame_photo(plate, strip2, (48, 1500, 1056, strip2.height))
    fnt5 = font(BOLD, 26)
    t5 = "All photographs and maps: Wikimedia Commons — public domain / CC0"
    draw.text((576 - draw.textlength(t5, font=fnt5) / 2, 1930), t5, font=fnt5, fill=NAVY)
    return plate


BUILDERS = [plate01, plate02, plate03, plate04, plate05, plate06,
            plate07, plate08, plate09, plate10, plate11, plate12]

if __name__ == "__main__":
    for i, fn in enumerate(BUILDERS, 1):
        plate = fn()
        out = os.path.join(OUT, f"plate-{i:02d}.jpg")
        plate.save(out, quality=88)
        print(f"wrote {out} {plate.size}")
