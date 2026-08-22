import os
from PIL import Image, ImageDraw, ImageFont

def create_mock_images():
    mock_dir = os.path.join(os.path.dirname(__file__), "mock_data")
    os.makedirs(mock_dir, exist_ok=True)
    
    # 1. Severe Pothole image
    pothole_path = os.path.join(mock_dir, "severe_pothole.jpg")
    img_pothole = Image.new("RGB", (640, 480), color=(55, 60, 68))
    draw = ImageDraw.Draw(img_pothole)
    # Draw road asphalt texture and deep pothole crater
    draw.rectangle([0, 0, 640, 480], fill=(45, 50, 58))
    draw.line([(0, 240), (640, 240)], fill=(230, 190, 40), width=6) # yellow road line
    draw.ellipse([180, 160, 460, 360], fill=(25, 25, 30), outline=(90, 80, 70), width=8)
    draw.ellipse([220, 200, 420, 320], fill=(15, 15, 20))
    draw.text((20, 20), "MOCK DATA: TC-001 Severe Pothole - Outer Ring Road", fill=(255, 255, 255))
    img_pothole.save(pothole_path, "JPEG", quality=90)
    print(f"Generated: {pothole_path}")

    # 2. Garbage Overflow image
    garbage_path = os.path.join(mock_dir, "garbage_overflow.jpg")
    img_garbage = Image.new("RGB", (640, 480), color=(100, 110, 95))
    draw = ImageDraw.Draw(img_garbage)
    # Draw sidewalk and overflowing bin
    draw.rectangle([0, 300, 640, 480], fill=(80, 80, 80)) # sidewalk
    draw.rectangle([250, 180, 390, 380], fill=(30, 90, 50), outline=(20, 60, 35), width=4) # green bin
    draw.polygon([(240, 180), (400, 180), (320, 120)], fill=(40, 110, 60)) # open lid
    draw.ellipse([200, 260, 440, 420], fill=(120, 100, 70)) # debris pile
    draw.text((20, 20), "MOCK DATA: TC-002 Overflowing Garbage - Indiranagar", fill=(255, 255, 255))
    img_garbage.save(garbage_path, "JPEG", quality=90)
    print(f"Generated: {garbage_path}")

if __name__ == "__main__":
    create_mock_images()
