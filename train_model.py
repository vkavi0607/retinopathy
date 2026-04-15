"""
DR Model Training Script
Trains MobileNetV3 Small for Diabetic Retinopathy Classification
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV3Small
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, Input
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from PIL import Image, ImageDraw
import warnings
warnings.filterwarnings('ignore')

# Suppress TensorFlow warnings
tf.get_logger().setLevel('ERROR')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'


def create_sample_training_data(num_samples=50, save_path='training_data'):
    """
    Create synthetic training data for DR classification
    Classes: 0=No DR, 1=Mild, 2=Moderate, 3=Severe
    """
    os.makedirs(f'{save_path}/train', exist_ok=True)
    os.makedirs(f'{save_path}/test', exist_ok=True)
    
    class_names = ['No_DR', 'Mild_DR', 'Moderate_DR', 'Severe_DR']
    
    for class_idx, class_name in enumerate(class_names):
        os.makedirs(f'{save_path}/train/{class_name}', exist_ok=True)
        os.makedirs(f'{save_path}/test/{class_name}', exist_ok=True)
    
    print("Creating synthetic training data...")
    
    # Create 10 samples per class (50 total)
    samples_per_class = 10
    
    # Class 0: No DR - Clean eye, mostly reddish with clear vessels
    for i in range(samples_per_class):
        img = create_no_dr_image()
        img.save(f'{save_path}/train/No_DR/sample_{i:02d}.jpg')
        
        # Test split (3 per class)
        if i < 3:
            img.save(f'{save_path}/test/No_DR/sample_{i:02d}.jpg')
    
    # Class 1: Mild DR - Few red spots (microaneurysms)
    for i in range(samples_per_class):
        img = create_mild_dr_image()
        img.save(f'{save_path}/train/Mild_DR/sample_{i:02d}.jpg')
        if i < 3:
            img.save(f'{save_path}/test/Mild_DR/sample_{i:02d}.jpg')
    
    # Class 2: Moderate DR - Multiple hemorrhages and exudates
    for i in range(samples_per_class):
        img = create_moderate_dr_image()
        img.save(f'{save_path}/train/Moderate_DR/sample_{i:02d}.jpg')
        if i < 3:
            img.save(f'{save_path}/test/Moderate_DR/sample_{i:02d}.jpg')
    
    # Class 3: Severe DR - Extensive damage, many hemorrhages
    for i in range(samples_per_class):
        img = create_severe_dr_image()
        img.save(f'{save_path}/train/Severe_DR/sample_{i:02d}.jpg')
        if i < 3:
            img.save(f'{save_path}/test/Severe_DR/sample_{i:02d}.jpg')
    
    print(f"✓ Created {samples_per_class * 4} training samples and {3 * 4} test samples")
    return f'{save_path}/train', f'{save_path}/test'


def create_no_dr_image():
    """Create synthetic healthy retina"""
    img = Image.new('RGB', (224, 224), color=(180, 80, 60))  # Base reddish
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Add optic disc (yellow circle)
    draw.ellipse([140, 80, 160, 100], fill=(220, 180, 80, 255), outline=(200, 160, 60))
    
    # Add some blood vessels (thin dark lines)
    for _ in range(8):
        x = np.random.randint(50, 200)
        y = np.random.randint(50, 200)
        draw.line([(x, y), (x+30, y+20)], fill=(100, 40, 20), width=2)
    
    # Add fovea (dark spot in center)
    draw.ellipse([105, 105, 125, 125], fill=(60, 20, 10, 255))
    
    return img


def create_mild_dr_image():
    """Create synthetic mild DR retina"""
    img = create_no_dr_image()
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Add few red spots (microaneurysms)
    for _ in range(5):
        x = np.random.randint(50, 200)
        y = np.random.randint(50, 200)
        r = np.random.randint(1, 3)
        draw.ellipse([x, y, x+r*2, y+r*2], fill=(200, 60, 40, 200))
    
    return img


def create_moderate_dr_image():
    """Create synthetic moderate DR retina"""
    img = create_mild_dr_image()
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Add more red spots and some yellow exudates
    for _ in range(10):
        x = np.random.randint(50, 200)
        y = np.random.randint(50, 200)
        # Red hemorrhages
        draw.ellipse([x, y, x+4, y+4], fill=(200, 30, 20, 200))
    
    # Add yellow exudates
    for _ in range(6):
        x = np.random.randint(50, 200)
        y = np.random.randint(50, 200)
        draw.ellipse([x, y, x+3, y+3], fill=(220, 200, 80, 180))
    
    return img


def create_severe_dr_image():
    """Create synthetic severe DR retina"""
    img = create_moderate_dr_image()
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Add multiple hemorrhages
    for _ in range(15):
        x = np.random.randint(40, 210)
        y = np.random.randint(40, 210)
        r = np.random.randint(2, 5)
        draw.ellipse([x, y, x+r*2, y+r*2], fill=(180, 20, 10, 220))
    
    # Add more exudates
    for _ in range(10):
        x = np.random.randint(40, 210)
        y = np.random.randint(40, 210)
        draw.ellipse([x, y, x+2, y+2], fill=(210, 190, 60, 200))
    
    # Darken areas (necrosis indicators)
    for _ in range(5):
        x = np.random.randint(50, 200)
        y = np.random.randint(50, 200)
        draw.ellipse([x, y, x+8, y+8], fill=(50, 20, 10, 150))
    
    return img


def build_model():
    """Build MobileNetV3Small model"""
    print("\nBuilding model...")
    
    # Load pre-trained MobileNetV3Small
    base_model = MobileNetV3Small(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    
    # Freeze base model
    base_model.trainable = False
    
    # Add custom layers
    inputs = Input(shape=(224, 224, 3))
    x = base_model(inputs, training=False)
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.3)(x)
    x = Dense(128, activation='relu')(x)
    x = Dropout(0.2)(x)
    outputs = Dense(4, activation='softmax')(x)
    
    model = Model(inputs=inputs, outputs=outputs)
    
    # Compile
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    print("✓ Model built successfully")
    return model


def train_model(model, train_path, test_path, epochs=20):
    """Train the model"""
    print(f"\nTraining model for {epochs} epochs...")
    
    # Data augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        zoom_range=0.2,
        horizontal_flip=True,
        vertical_flip=True,
        brightness_range=[0.8, 1.2]
    )
    
    # Test data - only rescale
    test_datagen = ImageDataGenerator(rescale=1./255)
    
    # Load training data
    train_generator = train_datagen.flow_from_directory(
        train_path,
        target_size=(224, 224),
        batch_size=4,
        class_mode='categorical'
    )
    
    # Load test data
    test_generator = test_datagen.flow_from_directory(
        test_path,
        target_size=(224, 224),
        batch_size=4,
        class_mode='categorical'
    )
    
    # Train model
    history = model.fit(
        train_generator,
        epochs=epochs,
        validation_data=test_generator,
        verbose=1
    )
    
    print("✓ Training complete!")
    return history


def save_model(model, filepath='models/dr_model_trained.h5'):
    """Save model weights"""
    os.makedirs('models', exist_ok=True)
    model.save(filepath)
    print(f"✓ Model saved to {filepath}")


if __name__ == '__main__':
    print("=" * 60)
    print("DR Model Training Pipeline")
    print("=" * 60)
    
    # Step 1: Create training data
    train_path, test_path = create_sample_training_data()
    
    # Step 2: Build model
    model = build_model()
    print(f"Model parameters: {model.count_params():,}")
    
    # Step 3: Train model
    train_model(model, train_path, test_path, epochs=20)
    
    # Step 4: Save model
    save_model(model)
    
    print("\n" + "=" * 60)
    print("✓ Training Complete! Model ready for inference.")
    print("=" * 60)
