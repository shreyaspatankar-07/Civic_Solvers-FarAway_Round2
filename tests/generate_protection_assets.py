import os
from PIL import Image, ImageDraw

def create_protection_assets():
    assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    os.makedirs(assets_dir, exist_ok=True)

    # 1. severe_pothole_01.jpg
    path_1 = os.path.join(assets_dir, "severe_pothole_01.jpg")
    img1 = Image.new("RGB", (640, 480), color=(48, 52, 58))
    draw1 = ImageDraw.Draw(img1)
    draw1.rectangle([0, 0, 640, 480], fill=(42, 46, 52))
    draw1.line([(0, 240), (640, 240)], fill=(220, 180, 30), width=6)
    draw1.ellipse([180, 160, 460, 360], fill=(20, 22, 26), outline=(80, 75, 65), width=8)
    draw1.text((20, 20), "ASSET: severe_pothole_01.jpg - Incident Report Photo", fill=(255, 255, 255))
    img1.save(path_1, "JPEG", quality=90)
    print(f"Generated: {path_1}")

    # 2. resolved_pothole_valid.jpg
    path_2 = os.path.join(assets_dir, "resolved_pothole_valid.jpg")
    img2 = Image.new("RGB", (640, 480), color=(60, 65, 70))
    draw2 = ImageDraw.Draw(img2)
    draw2.rectangle([0, 0, 640, 480], fill=(50, 54, 60))
    draw2.line([(0, 240), (640, 240)], fill=(240, 200, 40), width=6)
    # Fresh smooth asphalt patch
    draw2.rectangle([170, 150, 470, 370], fill=(30, 32, 35), outline=(100, 100, 100), width=2)
    draw2.text((20, 20), "ASSET: resolved_pothole_valid.jpg - Completed Repair Work", fill=(255, 255, 255))
    img2.save(path_2, "JPEG", quality=90)
    print(f"Generated: {path_2}")

if __name__ == "__main__":
    create_protection_assets()
