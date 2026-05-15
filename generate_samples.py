from PIL import Image, ImageDraw
import random
import os

def generate_eye(severity, filename):
    img = Image.new('RGB', (800, 800), color=(160 + random.randint(-15,15),
                                               60  + random.randint(-10,10),
                                               50  + random.randint(-10,10)))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Optic disc
    cx = random.randint(450, 550); cy = random.randint(350, 450)
    draw.ellipse([cx-50, cy-50, cx+50, cy+50], fill=(220,190,80,255))
    
    # Blood Vessels
    for _ in range(random.randint(15, 25)):
        x,y = random.randint(150, 650), random.randint(150, 650)
        draw.line([(x,y),(x+random.randint(50,150), y+random.randint(-100,100))],
                  fill=(90,35,18), width=random.randint(3,8))
                  
    # Mild: Microaneurysms (Dark spots)
    if severity >= 1:
        for _ in range(15 + severity * 10):
            x,y = random.randint(150, 650), random.randint(150, 650)
            r = random.randint(2, 6)
            draw.ellipse([x,y, x+r*2, y+r*2], fill=(80,10,10,255))
            
    # Moderate: Hard Exudates (Yellow deposits) and more hemorrhages
    if severity >= 2:
        for _ in range(25):
            x,y = random.randint(200, 600), random.randint(200, 600)
            draw.ellipse([x,y, x+8, y+8], fill=(230,210,90,200))
        for _ in range(10):
            x,y = random.randint(150, 650), random.randint(150, 650)
            r = random.randint(8, 15)
            draw.ellipse([x,y, x+r*2, y+r*2], fill=(120,20,15,220))

    # Severe: Large Hemorrhages, Cotton Wool spots (White)
    if severity >= 3:
        for _ in range(20):
            x,y = random.randint(100, 700), random.randint(100, 700)
            r = random.randint(15, 30)
            draw.ellipse([x,y, x+r*2, y+r*2], fill=(150,10,5,240))
        for _ in range(15):
            x,y = random.randint(200, 600), random.randint(200, 600)
            r = random.randint(10, 20)
            draw.ellipse([x,y, x+r*2, y+r*2], fill=(240,240,240,180))

    os.makedirs('sample_images', exist_ok=True)
    img.save(f'sample_images/{filename}')
    print(f"Generated: sample_images/{filename}")

generate_eye(0, '1_Healthy_No_DR.png')
generate_eye(1, '2_Mild_DR.png')
generate_eye(2, '3_Moderate_DR.png')
generate_eye(3, '4_Severe_DR.png')
print("All images generated successfully in 'sample_images' folder!")
