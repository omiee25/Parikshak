from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "generated"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size: int):
    candidates = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "C:/Windows/Fonts/times.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def genuine_certificate():
    image = Image.new("RGB", (1400, 950), "#f9f5ee")
    draw = ImageDraw.Draw(image)
    title_font = get_font(52)
    body_font = get_font(30)
    small_font = get_font(24)

    draw.rounded_rectangle((50, 50, 1350, 900), radius=24, outline="#936f3f", width=6)
    draw.text((460, 110), "Scholarship Verification", fill="#1c3b5b", font=title_font)
    lines = [
        "Student Name: Aditi Kulkarni",
        "Application ID: SCH-2026-0481",
        "Aadhaar: 4821 6671 9904",
        "Date of Issue: 12/04/2026",
        "Institute: National Science College Pune",
        "Status: Provisionally Approved",
    ]
    y = 250
    for line in lines:
        draw.text((150, y), line, fill="#222222", font=body_font)
        y += 92
    draw.ellipse((1020, 620, 1230, 830), outline="#9b1b30", width=10)
    draw.text((1060, 700), "STAMP", fill="#9b1b30", font=small_font)
    draw.line((960, 830, 1210, 830), fill="#1b1b1b", width=4)
    draw.text((1030, 840), "Officer Signature", fill="#333333", font=small_font)
    image.save(OUT_DIR / "genuine_certificate.png")


def forged_certificate():
    image = Image.open(OUT_DIR / "genuine_certificate.png").convert("RGB")
    draw = ImageDraw.Draw(image)
    altered_font = get_font(37)
    altered_small = get_font(33)

    draw.rectangle((520, 242, 980, 298), fill="#f9f5ee")
    draw.text((525, 245), "Aditi Kulkrani", fill="#111111", font=altered_font)

    draw.rectangle((470, 425, 860, 480), fill="#f9f5ee")
    draw.text((478, 428), "2026-04-12", fill="#111111", font=altered_small)

    fake_stamp = Image.new("RGBA", (210, 210), (0, 0, 0, 0))
    stamp_draw = ImageDraw.Draw(fake_stamp)
    stamp_draw.ellipse((8, 8, 202, 202), outline="#e64141", width=8)
    stamp_draw.text((46, 92), "URGENT", fill="#e64141", font=get_font(32))
    fake_stamp = fake_stamp.rotate(17, expand=True)
    image.paste(fake_stamp, (920, 540), fake_stamp)

    draw.rectangle((970, 810, 1235, 860), fill="#f9f5ee")
    draw.text((980, 815), "New Sign", fill="#2a2a2a", font=altered_small)
    image.save(OUT_DIR / "forged_certificate.png")


def sample_pdf_bundle():
    genuine = Image.open(OUT_DIR / "genuine_certificate.png").convert("RGB")
    forged = Image.open(OUT_DIR / "forged_certificate.png").convert("RGB")
    genuine.save(OUT_DIR / "verification_bundle.pdf", save_all=True, append_images=[forged])


if __name__ == "__main__":
    genuine_certificate()
    forged_certificate()
    sample_pdf_bundle()
    print(f"Generated demo files in {OUT_DIR}")
