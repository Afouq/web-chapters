"""Re-theme a course pptx in the site's Cyber Developer style. Content is left as it is;
only colours, fonts, backgrounds and framing change."""
import sys, io, re, copy
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_COLOR_TYPE, MSO_FILL_TYPE
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER
from lxml import etree
from PIL import Image, ImageDraw, ImageFont, ImageFilter

src, dst, num, title = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
WHITE = RGBColor(0xFF, 0xFF, 0xFF); TEXT = RGBColor(0xE2, 0xE8, 0xF0); CYAN = RGBColor(0x22, 0xD3, 0xEE)
BLUE = RGBColor(0x60, 0xA5, 0xFA); GREEN = RGBColor(0xA3, 0xE6, 0x35); PANEL = RGBColor(0x11, 0x1C, 0x38)
PANEL2 = RGBColor(0x0E, 0x17, 0x30); HEAD = RGBColor(0x17, 0x30, 0x6B)
TITLE_FONT, BODY_FONT, CODE_FONT = "Segoe UI Semibold", "Segoe UI", "Consolas"
MONO = ("courier", "consolas", "lucida console", "monaco", "menlo", "mono")

def background_png(w=1920, h=1080):
    im = Image.new("RGB", (w, h), (11, 16, 32)); px = im.load()
    for y in range(h):
        for x in range(0, w, 4):
            t = (x / w * 0.5 + y / h * 0.5)
            c = (int(11 + 6 * t), int(16 + 12 * t), int(32 + 24 * t))
            for k in range(4):
                if x + k < w: px[x + k, y] = c
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse((w - 700, -420, w + 300, 420), fill=(29, 78, 216, 70)); g.ellipse((-380, h - 330, 380, h + 380), fill=(8, 145, 178, 45))
    glow = glow.filter(ImageFilter.GaussianBlur(120)); im = Image.alpha_composite(im.convert("RGBA"), glow)
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(grid)
    for x in range(0, w, 48): d.line((x, 0, x, h), fill=(148, 163, 184, 14))
    for y in range(0, h, 48): d.line((0, y, w, y), fill=(148, 163, 184, 14))
    im = Image.alpha_composite(im, grid)
    deco = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(deco)
    mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 260)
    d.text((w - 560, h - 360), "</>", font=mono, fill=(96, 165, 250, 16))
    d.rectangle((0, 0, w, 30), fill=(9, 13, 26, 230)); d.line((0, 30, w, 30), fill=(96, 165, 250, 60))
    for i, col in enumerate([(248, 113, 113), (251, 191, 36), (52, 211, 153)]):
        d.ellipse((18 + i * 22, 9, 30 + i * 22, 21), fill=col + (255,))
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 16)
    d.text((100, 6), f"chapter_{num:02d}.pptx  —  Web Development I  ·  {title}", font=small, fill=(148, 163, 184, 255))
    d.line((0, h - 3, w, h - 3), fill=(34, 211, 238, 120), width=3)
    gx = 250; d.line((gx, 30, gx, h), fill=(96, 165, 250, 28))
    tiny = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 15)
    import random; random.seed(num)
    for i, y in enumerate(range(70, h - 40, 34)):
        d.text((gx - 44, y), f"{i+1:02d}", font=tiny, fill=(148, 163, 184, 45))
        ln = random.randint(40, 150); ind = random.choice([0, 0, 16, 32])
        col = random.choice([(96, 165, 250, 26), (167, 139, 250, 22), (34, 211, 238, 22), (163, 230, 53, 18)])
        d.rounded_rectangle((36 + ind, y + 5, 36 + ind + ln, y + 13), radius=4, fill=col)
    im = Image.alpha_composite(im, deco).convert("RGB")
    b = io.BytesIO(); im.save(b, "PNG"); b.seek(0); return b

def lum(rgb): return (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255

def color_of(font):
    try:
        if font.color and font.color.type == MSO_COLOR_TYPE.RGB: return font.color.rgb
    except Exception: pass
    return None

CODE_RE = re.compile(r"^\s*(<!--|</?[a-zA-Z!][^>]*>.*>\s*$|[#.]?[\w-]+(\s*,\s*[\w-]+)*\s*\{|\}|var |let |const |function |document\.|alert\s*\(|confirm\s*\(|prompt\s*\(|if\s*\(|else\b|//|/\*|\*/|\w+\s*=\s*[^=].*;\s*$)")

def is_code_para(p):
    t = p.text.strip()
    if not t: return False
    for r in p.runs:
        if r.font.name and r.font.name.lower().startswith(MONO): return True
        if r.font.name and any(m in r.font.name.lower() for m in MONO): return True
    if re.match(r"^<[/!]?[a-zA-Z]", t):
        notags = re.sub(r"<[^>]*>", "", t).strip()
        return t.endswith((">", ";", "{")) or len(notags) < 40
    return bool(CODE_RE.match(t))

def style_text(tf, title=False, in_table=False):
    paras = [p for p in tf.paragraphs if p.text.strip()]
    flags = [is_code_para(p) for p in paras]
    block = (not title) and paras and sum(flags) / len(paras) >= 0.5 and len(paras) >= 2
    for p in tf.paragraphs:
        t = p.text.strip()
        prose = len(t.split()) >= 6 and not re.search(r"[{};<>=]", t)
        code = (not title) and ((block and not prose) or is_code_para(p))
        for r in p.runs:
            f = r.font; old = color_of(f)
            if title:
                f.name = TITLE_FONT; f.color.rgb = WHITE
            elif code:
                f.name = CODE_FONT; f.color.rgb = GREEN
            else:
                f.name = BODY_FONT
                if old is not None and lum(old) >= 0.45 and not (old[0] > 200 and old[1] > 200 and old[2] > 200):
                    # bright emphasis colour from the slide: keep it visible in the theme
                    f.color.rgb = CYAN if (old[0] > 180 and old[1] < 90 and old[2] < 90) else old
                elif old is not None and (old[0] > 180 and old[1] < 90 and old[2] < 90):
                    f.color.rgb = CYAN
                else:
                    f.color.rgb = TEXT

def style_shape(sh, slide_w):
    st = sh.shape_type
    if st == MSO_SHAPE_TYPE.GROUP:
        for s in sh.shapes: style_shape(s, slide_w)
        return
    if getattr(sh, "has_table", False) and sh.has_table:
        for ri, row in enumerate(sh.table.rows):
            for cell in row.cells:
                cell.fill.solid(); cell.fill.fore_color.rgb = HEAD if ri == 0 else (PANEL if ri % 2 else PANEL2)
                style_text(cell.text_frame)
                tcPr = cell._tc.get_or_add_tcPr()
                for tag in ("lnL", "lnR", "lnT", "lnB"):
                    for old in tcPr.findall(f"a:{tag}", NS): tcPr.remove(old)
                for tag in ("lnL", "lnR", "lnT", "lnB"):
                    ln = etree.Element(f"{{{NS['a']}}}{tag}", w="9525")
                    sf = etree.SubElement(ln, f"{{{NS['a']}}}solidFill"); etree.SubElement(sf, f"{{{NS['a']}}}srgbClr", val="2B4A86")
                    fill = tcPr.find("a:solidFill", NS)
                    if fill is not None: fill.addprevious(ln)
                    else: tcPr.append(ln)
                for p in cell.text_frame.paragraphs:
                    for r in p.runs:
                        if ri == 0: r.font.color.rgb = WHITE
        return
    if st == MSO_SHAPE_TYPE.PICTURE or (st == MSO_SHAPE_TYPE.PLACEHOLDER and sh.__class__.__name__ == "PlaceholderPicture"):
        try:
            if sh.width > slide_w * 0.22:
                sh.line.color.rgb = BLUE; sh.line.width = Pt(1.25)
        except Exception: pass
        return
    try:
        if sh.fill.type == MSO_FILL_TYPE.SOLID and sh.fill.fore_color.type == MSO_COLOR_TYPE.RGB and lum(sh.fill.fore_color.rgb) > 0.6:
            sh.fill.fore_color.rgb = PANEL; sh.line.color.rgb = BLUE
    except Exception: pass
    if sh.has_text_frame:
        is_title = sh.is_placeholder and sh.placeholder_format.type in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE, PP_PLACEHOLDER.VERTICAL_TITLE)
        style_text(sh.text_frame, title=is_title)

def drop_bg(el):
    cs = el.find("p:cSld", NS); bg = cs.find("p:bg", NS)
    if bg is not None: cs.remove(bg)

def light_footer(blob):
    im = Image.open(io.BytesIO(blob)).convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and (r + g + b) < 600 and not (r > 200 and g > 100 and b < 80): px[x, y] = (148, 163, 184, a)
    o = io.BytesIO(); im.save(o, "PNG"); return o.getvalue()

prs = Presentation(src); W = prs.slide_width
png = background_png()
for m in prs.slide_masters:
    part, rid = m.part.get_or_add_image_part(png)
    cs = m._element.find("p:cSld", NS); old = cs.find("p:bg", NS)
    if old is not None: cs.remove(old)
    bg = etree.SubElement(cs, f"{{{NS['p']}}}bg"); cs.remove(bg); cs.insert(0, bg)
    bgpr = etree.SubElement(bg, f"{{{NS['p']}}}bgPr")
    bf = etree.SubElement(bgpr, f"{{{NS['a']}}}blipFill", dpi="0", rotWithShape="1")
    etree.SubElement(bf, f"{{{NS['a']}}}blip", {f"{{{NS['r']}}}embed": rid})
    etree.SubElement(bf, f"{{{NS['a']}}}srcRect"); st = etree.SubElement(bf, f"{{{NS['a']}}}stretch"); etree.SubElement(st, f"{{{NS['a']}}}fillRect")
    etree.SubElement(bgpr, f"{{{NS['a']}}}effectLst")
    for sh in m.shapes:
        if sh.has_text_frame: style_text(sh.text_frame, title=(sh.placeholder_format.type == PP_PLACEHOLDER.TITLE) if sh.is_placeholder else False)
    done = set()
    for lay in m.slide_layouts:
        drop_bg(lay._element)
        for sh in list(lay.shapes):
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE and sh.top > prs.slide_height * 0.85 and sh.height < prs.slide_height * 0.08:
                rel = sh._element.find(".//a:blip", NS).get(f"{{{NS['r']}}}embed")
                ip = lay.part.related_part(rel)
                if id(ip) not in done: ip._blob = light_footer(ip.blob); done.add(id(ip))
            elif sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                sh._element.getparent().remove(sh._element)   # decorative pattern pictures
            elif sh.has_text_frame:
                style_text(sh.text_frame, title=sh.is_placeholder and sh.placeholder_format.type in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE))
for s in prs.slides:
    drop_bg(s._element)
    for sh in s.shapes: style_shape(sh, W)
prs.save(dst)
print("saved", dst)
