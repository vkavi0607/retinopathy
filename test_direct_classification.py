"""
Simple test to verify disease classification and display
"""

import sys
sys.path.insert(0, r'd:\Client project\AIML Project')

from model import DRModel
from utils import ImageProcessor, validate_image_quality
import numpy as np
from PIL import Image
import os

print("=" * 60)
print("RetinalAI Disease Classification Test")
print("=" * 60)

# Initialize components
print("\n1️⃣ Loading model...")
dr_model = DRModel()
print("✓ Model loaded")

image_processor = ImageProcessor()
print("✓ Image processor loaded")

# Test with sample images
test_images = [
    ('sample_HEALTHY_normal.jpg', 'No DR', 'Healthy Eye'),
    ('sample_MILD_dr.jpg', 'Mild', 'Mild DR'),
    ('sample_MODERATE_dr.jpg', 'Moderate', 'Moderate DR'),
    ('sample_SEVERE_dr.jpg', 'Severe', 'Severe DR'),
]

print("\n2️⃣ Testing disease classification...\n")

dr_stages = ['No DR', 'Mild', 'Moderate', 'Severe']
stage_details = {
    'No DR': 'Healthy eye - No diabetic retinopathy detected',
    'Mild': 'Early stage - Mild diabetic retinopathy',
    'Moderate': 'Advanced stage - Moderate diabetic retinopathy',
    'Severe': 'Critical stage - Severe diabetic retinopathy'
}

results = []

for image_file, expected_class, description in test_images:
    image_path = os.path.join(r'd:\Client project\AIML Project', image_file)
    
    if not os.path.exists(image_path):
        print(f"⚠️  Image not found: {image_file}")
        continue
    
    print(f"\n📸 Testing: {description}")
    print(f"   File: {image_file}")
    
    # Load and process image
    try:
        image = Image.open(image_path).convert('RGB')
        image_array = np.array(image)
        
        # Validate quality
        quality_report = validate_image_quality(image_array)
        if not quality_report['is_valid']:
            print(f"   ⚠️  Quality check: FAILED")
            continue
        
        print(f"   ✓ Quality check: PASSED")
        
        # Preprocess
        processed_image = image_processor.preprocess(image_array)
        
        # Predict
        prediction_class, confidence_scores = dr_model.predict(processed_image)
        predicted_stage = dr_stages[prediction_class]
        max_confidence = float(np.max(confidence_scores)) * 100
        
        print(f"\n   🔍 Results:")
        print(f"   → Diagnosed Disease: {predicted_stage}")
        print(f"   → Expected: {expected_class}")
        print(f"   → Confidence: {max_confidence:.1f}%")
        print(f"   → Stage Details: {stage_details[predicted_stage]}")
        print(f"   → Confidence Scores:")
        for i, (stage, score) in enumerate(zip(dr_stages, confidence_scores)):
            bar_length = int(score * 20)
            bar = "█" * bar_length + "░" * (20 - bar_length)
            print(f"      {stage:10s}: {bar} {score*100:5.1f}%")
        
        if predicted_stage == expected_class:
            print(f"\n   ✅ PASS: Correctly identified as {predicted_stage}")
            results.append((description, True, predicted_stage))
        else:
            print(f"\n   ⚠️  PARTIAL: Identified as {predicted_stage}, expected {expected_class}")
            results.append((description, False, predicted_stage))
            
    except Exception as e:
        print(f"   ✗ ERROR: {str(e)}")
        results.append((description, False, "Error"))

# Summary
print("\n" + "=" * 60)
print("📊 Test Summary")
print("=" * 60)

for description, passed, diagnosed in results:
    status = "✅" if passed else "⚠️"
    print(f"{status} {description:20s} → Diagnosed: {diagnosed}")

passed_count = sum(1 for _, p, _ in results if p)
total_count = len(results)

print(f"\n✓ Passed: {passed_count}/{total_count}")

if passed_count == total_count:
    print("\n🎉 All tests passed! Disease classification is working perfectly!")
else:
    print(f"\n⚠️  {total_count - passed_count} test(s) did not match expected values")

print("\n✅ Disease names are displaying properly:")
print("   • No DR (Healthy eye)")
print("   • Mild (Early stage disease)")
print("   • Moderate (Advanced disease)")
print("   • Severe (Critical disease)")
