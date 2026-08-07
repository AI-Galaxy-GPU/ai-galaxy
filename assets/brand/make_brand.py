from PIL import Image, ImageDraw, ImageFont

BRAND_DIR = "/Users/zhaoli/Downloads/zhixing-cloud/assets/brand"

logo = Image.open(f"{BRAND_DIR}/logo.png").convert("RGBA")
logo.thumbnail((512, 512))

def render_logo_to(height):
    w = int(logo.width * height / logo.height)
    return logo.resize((w, height), Image.LANCZOS)

def white_bg(w, h):
    return Image.new("RGBA", (w, h), (255, 255, 255, 255))

def font(path, size):
    return ImageFont.truetype(path, size)

HIRAGINO = "/System/Library/Fonts/Hiragino Sans GB.ttc"
HELVETICA = "/System/Library/Fonts/HelveticaNeue.ttc"

def draw_center(draw, cx, y, text, fnt, fill):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=fnt, fill=fill)
    return tw

# ---- Social preview 1280x640 ----
canvas = white_bg(1280, 640)
logo_h = 250
lg = render_logo_to(logo_h)
lx = (1280 - lg.width) // 2
ly = 78
canvas.paste(lg, (lx, ly), lg)

draw = ImageDraw.Draw(canvas)
f1 = font(HIRAGINO, 68)
f2 = font(HELVETICA, 40)
f3 = font(HIRAGINO, 30)
draw_center(draw, 640, ly + logo_h + 26, "智星云", f1, (35, 35, 35))
draw_center(draw, 640, ly + logo_h + 26 + 92, "AI GALAXY", f2, (140, 140, 140))
draw_center(draw, 640, ly + logo_h + 26 + 92 + 58, "GPU 算力服务平台", f3, (170, 170, 170))
canvas.convert("RGB").save(f"{BRAND_DIR}/social-preview.png")

# ---- Repo avatar 512x512 ----
avatar = white_bg(512, 512)
pad_ratio = 0.78
lg2 = render_logo_to(int(512 * pad_ratio))
ax = (512 - lg2.width) // 2
ay = (512 - lg2.height) // 2
avatar.paste(lg2, (ax, ay), lg2)
avatar.convert("RGB").save(f"{BRAND_DIR}/avatar.png")

print("done")
