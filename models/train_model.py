"""
DR Model Training Script
Trains the custom 4-block CNN for Diabetic Retinopathy Classification.
Architecture matches quick_train.py: 128x128 input, rescale=1./255.
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models, regularizers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
from PIL import Image, ImageDraw
import warnings
warnings.filterwarnings('ignore')

# Suppress TensorFlow warnings
tf.get_logger().setLevel('ERROR')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

IMG_SIZE = 128  # Must match quick_train.py and image_processor.py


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
    """Create synthetic healthy retina (128x128)"""
    img = Image.new('RGB', (IMG_SIZE, IMG_SIZE), color=(155, 52, 38))
    draw = ImageDraw.Draw(img, 'RGBA')
    # Optic disc
    draw.ellipse([78, 44, 98, 62], fill=(215, 182, 72, 255))
    # Blood vessels
    for _ in range(8):
        x = np.random.randint(20, IMG_SIZE - 20)
        y = np.random.randint(20, IMG_SIZE - 20)
        draw.line([(x, y), (x+15, y+10)], fill=(75, 24, 18), width=1)
    # Fovea
    draw.ellipse([50, 55, 62, 67], fill=(30, 10, 5, 255))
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
    """Build custom 4-block CNN matching quick_train.py architecture"""
    print("\nBuilding custom CNN model (128x128 input)...")
    reg = regularizers.l2(1e-4)

    model = models.Sequential([
        # Block 1
        layers.Conv2D(32, 3, padding='same', activation='relu',
                      kernel_regularizer=reg, input_shape=(IMG_SIZE, IMG_SIZE, 3)),
        layers.BatchNormalization(),
        layers.Conv2D(32, 3, padding='same', activation='relu', kernel_regularizer=reg),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        layers.Dropout(0.2),
        # Block 2
        layers.Conv2D(64, 3, padding='same', activation='relu', kernel_regularizer=reg),
        layers.BatchNormalization(),
        layers.Conv2D(64, 3, padding='same', activation='relu', kernel_regularizer=reg),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        layers.Dropout(0.25),
        # Block 3
        layers.Conv2D(128, 3, padding='same', activation='relu', kernel_regularizer=reg),
        layers.BatchNormalization(),
        layers.Conv2D(128, 3, padding='same', activation='relu', kernel_regularizer=reg),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        layers.Dropout(0.3),
        # Block 4
        layers.Conv2D(256, 3, padding='same', activation='relu', kernel_regularizer=reg),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        layers.Dropout(0.35),
        # Head
        layers.GlobalAveragePooling2D(),
        layers.Dense(256, activation='relu', kernel_regularizer=reg),
        layers.BatchNormalization(),
        layers.Dropout(0.4),
        layers.Dense(128, activation='relu', kernel_regularizer=reg),
        layers.Dropout(0.3),
        layers.Dense(4, activation='softmax'),
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(5e-4),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    print(f"  Parameters: {model.count_params():,}")
    return model


def train_model(model, train_path, test_path, epochs=20):
    """Train the custom CNN model"""
    print(f"\nTraining model for {epochs} epochs...")

    # Augmentation matches quick_train.py (light, preserves class features)
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        zoom_range=0.1,
        horizontal_flip=True,
        brightness_range=[0.85, 1.15],
        fill_mode='nearest'
    )
    test_datagen = ImageDataGenerator(rescale=1./255)

    train_generator = train_datagen.flow_from_directory(
        train_path,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=32,
        class_mode='categorical'
    )
    test_generator = test_datagen.flow_from_directory(
        test_path,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=32,
        class_mode='categorical',
        shuffle=False
    )

    callbacks = [
        ModelCheckpoint('models/dr_model_trained.h5', monitor='val_accuracy',
                        save_best_only=True, verbose=1),
        EarlyStopping(monitor='val_loss', patience=12,
                      restore_best_weights=True, verbose=1),
        ReduceLROnPlateau(monitor='val_loss', factor=0.3,
                          patience=4, min_lr=1e-7, verbose=1),
    ]

    history = model.fit(
        train_generator,
        epochs=epochs,
        validation_data=test_generator,
        callbacks=callbacks,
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
