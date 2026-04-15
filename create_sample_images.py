#!/usr/bin/env python3
"""
Create sample retinal eye images - healthy and diseased for visual demonstration
"""
from PIL import Image, ImageDraw
import random
import os

def create_healthy_eye():
    """Create a healthy normal retina without disease"""
    img = Image.new('RGB', (512, 512), color=(130, 90, 50))  # Brown retinal background
    draw = ImageDraw.Draw(img)
    
    # Optic disc (yellowish/cream colored round area)
    disc_x, disc_y = 256, 150
    draw.ellipse([disc_x-100, disc_y-100, disc_x+100, disc_y+100], 
                 fill=(240, 200, 120), outline=(200, 150, 80), width=5)
    
    # Cup inside optic disc (darker center)
    draw.ellipse([disc_x-50, disc_y-50, disc_x+50, disc_y+50],
                 fill=(100, 70, 40), outline=(80, 50, 20), width=3)
    
    # Healthy blood vessels - RED/ORANGE branches from optic disc
    # Main vertical vessel
    draw.line([(disc_x, disc_y+100), (disc_x, 450)], fill=(200, 80, 40), width=4)
    draw.line([(disc_x, disc_y+100), (disc_x, 450)], fill=(220, 100, 60), width=2)
    
    # Main horizontal vessel
    draw.line([(disc_x-100, disc_y), (100, disc_y)], fill=(200, 80, 40), width=4)
    draw.line([(disc_x+100, disc_y), (400, disc_y)], fill=(200, 80, 40), width=4)
    
    # Branch vessels
    draw.line([(disc_x, disc_y+100), (150, 350)], fill=(180, 70, 30), width=3)
    draw.line([(disc_x, disc_y+100), (350, 350)], fill=(180, 70, 30), width=3)
    
    # Macula (dark central area, normal)
    draw.ellipse([256-70, 360-70, 256+70, 360+70],
                 fill=(80, 50, 20), outline=(60, 40, 10), width=3)
    
    # Add some texture to make it look realistic
    for _ in range(100):
        x = random.randint(0, 512)
        y = random.randint(0, 512)
        color = random.choice([(140, 100, 60), (120, 80, 50), (100, 60, 40)])
        draw.point((x, y), fill=color)
    
    return img

def create_diseased_eye_mild():
    """Create retina with MILD diabetic retinopathy"""
    img = create_healthy_eye()
    draw = ImageDraw.Draw(img)
    
    # Add MICROANEURYSMS (tiny red dots) - early sign
    for _ in range(8):
        x = random.randint(150, 400)
        y = random.randint(200, 400)
        draw.ellipse([x-3, y-3, x+3, y+3], fill=(220, 60, 50))  # Bright red spot
    
    # Add small HEMORRHAGES (darker red bleeds)
    for _ in range(4):
        x = random.randint(150, 400)
        y = random.randint(200, 400)
        r = random.randint(4, 7)
        draw.ellipse([x-r, y-r, x+r, y+r], fill=(140, 40, 30))  # Dark red
    
    return img

def create_diseased_eye_moderate():
    """Create retina with MODERATE diabetic retinopathy"""
    img = create_healthy_eye()
    draw = ImageDraw.Draw(img)
    
    # Multiple HEMORRHAGES (bleeding spots)
    for _ in range(15):
        x = random.randint(100, 450)
        y = random.randint(150, 450)
        r = random.randint(8, 15)
        color = (random.randint(80, 140), random.randint(20, 50), random.randint(20, 50))
        draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
    
    # EXUDATES (yellow/white waxy deposits)
    for _ in range(12):
        x = random.randint(100, 450)
        y = random.randint(150, 450)
        r = random.randint(5, 10)
        draw.ellipse([x-r, y-r, x+r, y+r], fill=(255, 220, 100))
    
    # VENOUS BEADING (thickened irregular vessels)
    draw.line([(100, 200), (450, 200)], fill=(180, 60, 40), width=6)
    draw.line([(120, 210), (430, 190)], fill=(200, 80, 50), width=5)
    
    return img

def create_diseased_eye_severe():
    """Create retina with SEVERE diabetic retinopathy"""
    img = create_healthy_eye()
    draw = ImageDraw.Draw(img)
    
    # Extensive HEMORRHAGES (widespread bleeding)
    for _ in range(30):
        x = random.randint(50, 480)
        y = random.randint(100, 480)
        r = random.randint(12, 25)
        color = (random.randint(40, 100), random.randint(0, 30), random.randint(0, 30))
        draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
    
    # Widespread EXUDATES
    for _ in range(25):
        x = random.randint(50, 480)  
        y = random.randint(100, 480)
        r = random.randint(8, 15)
        draw.ellipse([x-r, y-r, x+r, y+r], fill=(255, 200, 80))
    
    # NEOVASCULARIZATION (abnormal new vessels) - bright orange lines
    for _ in range(8):
        x_start = random.randint(100, 400)
        y_start = random.randint(150, 400)
        for _ in range(4):
            x_end = x_start + random.randint(-80, 80)
            y_end = y_start + random.randint(-80, 80)
            draw.line([(x_start, y_start), (x_end, y_end)], fill=(255, 150, 80), width=4)
            x_start, y_start = x_end, y_end
    
    # Severe vessel changes - thick abnormal vessels
    draw.line([(80, 300), (480, 300)], fill=(180, 40, 40), width=10)
    draw.line([(260, 100), (260, 480)], fill=(200, 60, 60), width=10)
    
    return img

# Create all sample images
print("=" * 70)
print("CREATING SAMPLE RETINAL EYE IMAGES FOR DEMONSTRATION")
print("=" * 70)

samples = {
    'sample_HEALTHY_normal.jpg': ('HEALTHY - No Disease', create_healthy_eye()),
    'sample_MILD_dr.jpg': ('MILD DR - Early Stage', create_diseased_eye_mild()),
    'sample_MODERATE_dr.jpg': ('MODERATE DR - Advanced', create_diseased_eye_moderate()),
    'sample_SEVERE_dr.jpg': ('SEVERE DR - Critical', create_diseased_eye_severe()),
}

print("\n✅ GENERATING SAMPLE IMAGES:\n")

for filename, (description, image) in samples.items():
    # Save with good quality
    image.save(filename, 'JPEG', quality=95, optimize=False)
    size_kb = os.path.getsize(filename) / 1024
    print(f"✓ {filename:30} ({size_kb:6.1f} KB) - {description}")

print("\n" + "=" * 70)
print("SAMPLE IMAGES CREATED - USE FOR TESTING")
print("=" * 70)

print("\n📁 Files Generated:")
print("  1. sample_HEALTHY_normal.jpg      - Normal healthy retina (NO disease)")
print("  2. sample_MILD_dr.jpg              - Mild DR (microaneurysms visible)")
print("  3. sample_MODERATE_dr.jpg          - Moderate DR (lots of hemorrhages)")
print("  4. sample_SEVERE_dr.jpg            - Severe DR (critical condition)")

print("\n📊 DISEASE INDICATORS IN EACH IMAGE:")
print("\n  HEALTHY (Normal):")
print("    ✓ Clean yellowish optic disc")
print("    ✓ Healthy red/orange blood vessels")
print("    ✓ Dark central macula")
print("    ✓ NO hemorrhages (no red spots)")
print("    ✓ NO exudates (no yellow deposits)")

print("\n  MILD DR (Stage 1):")
print("    ⚠ Tiny red dots (microaneurysms)")
print("    ⚠ Small dark bleeding spots")
print("    ⚠ Cotton wool spots may appear")
print("    ⚠ Still relatively clean appearance")

print("\n  MODERATE DR (Stage 2):")
print("    🔴 Multiple dark red hemorrhages")
print("    🔴 Yellow/white exudates (deposits)")
print("    🔴 Thickened irregular vessels")
print("    🔴 Blood vessel blockages visible")
print("    🔴 Requires regular monitoring")

print("\n  SEVERE DR (Stage 3+):")
print("    🚨 Extensive dark red bleeding")
print("    🚨 Widespread yellow deposits")
print("    🚨 Abnormal new vessels (orange lines)")
print("    🚨 Thick distorted blood vessels")
print("    🚨 HIGH BLINDNESS RISK - Emergency!")

print("\n" + "=" * 70)
print("✅ Ready for testing! Upload these to RetinalAI to test disease detection.")
print("=" * 70)
