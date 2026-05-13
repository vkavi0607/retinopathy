"""
RetinalAI - Dataset Downloader + Model Trainer
============================================================
This script:
  1. Downloads the APTOS 2019 Blindness Detection dataset from Kaggle
  2. Organizes images into train/val folders by DR severity
  3. Trains MobileNetV3Small model with transfer learning
  4. Saves trained model to models/dr_model_trained.h5

HOW TO USE:
-----------
Step 1: Create a Kaggle account at https://www.kaggle.com
Step 2: Go to https://www.kaggle.com/settings/account → "Create New Token"
        This downloads kaggle.json
Step 3: Place kaggle.json at:
        Windows: C:\\Users\\<YourName>\\.kaggle\\kaggle.json
Step 4: Run:  python models/download_and_train.py
"""

import os
import sys
import shutil
import zipfile
import json
import numpy as np
import warnings
warnings.filterwarnings('ignore')

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────
DATASET    = "mariaherrerot/aptos2019-blindness-detection-with-png"   # fallback public mirror
COMPETITION = "aptos2019-blindness-detection"                          # official competition
DOWNLOAD_DIR = "dataset/aptos2019"
MODEL_SAVE   = "models/dr_model_trained.h5"
IMG_SIZE     = 224
BATCH_SIZE   = 16
EPOCHS       = 20
LEARNING_RATE = 0.0005

# DR label map  (APTOS uses 0-4; we collapse 3+4 → Severe)
LABEL_MAP = {0: "No_DR", 1: "Mild_DR", 2: "Moderate_DR", 3: "Severe_DR", 4: "Severe_DR"}
CLASSES   = ["No_DR", "Mild_DR", "Moderate_DR", "Severe_DR"]


# ─────────────────────────────────────────────
# 1.  CHECK KAGGLE CREDENTIALS
# ─────────────────────────────────────────────
def check_kaggle_credentials():
    kaggle_path = os.path.join(os.path.expanduser("~"), ".kaggle", "kaggle.json")
    if not os.path.exists(kaggle_path):
        print("\n" + "="*60)
        print("  ❌  kaggle.json NOT FOUND")
        print("="*60)
        print("""
To download the APTOS 2019 retinal dataset, you need a Kaggle API key.

STEPS:
  1. Go to: https://www.kaggle.com  (create account if needed)
  2. Click your profile photo → Settings
  3. Scroll to 'API' section → Click 'Create New Token'
  4. A file called 'kaggle.json' will be downloaded
  5. Move it to:
       Windows: C:\\Users\\<YourName>\\.kaggle\\kaggle.json

Then run this script again.
""")
        print("="*60)
        print("\n💡 Alternative: Run with --synthetic flag to train on")
        print("   synthetic data right now (demo accuracy ~60-70%):\n")
        print("   python models/download_and_train.py --synthetic\n")
        return False
    print("  ✅  Kaggle credentials found!")
    return True


# ─────────────────────────────────────────────
# 2.  DOWNLOAD DATASET
# ─────────────────────────────────────────────
def download_aptos(download_dir):
    import kaggle
    print(f"\n📥  Downloading APTOS 2019 dataset...")
    print(f"    Destination: {download_dir}")
    os.makedirs(download_dir, exist_ok=True)

    try:
        # Try competition download first
        kaggle.api.competition_download_files(
            COMPETITION,
            path=download_dir,
            quiet=False
        )
        print("  ✅  Competition dataset downloaded!")
    except Exception as e:
        print(f"  ⚠️  Competition download failed ({e}), trying dataset mirror...")
        try:
            kaggle.api.dataset_download_files(
                DATASET,
                path=download_dir,
                unzip=True,
                quiet=False
            )
            print("  ✅  Dataset mirror downloaded!")
        except Exception as e2:
            print(f"  ❌  Both downloads failed: {e2}")
            return False

    # Unzip if needed
    for f in os.listdir(download_dir):
        if f.endswith('.zip'):
            print(f"  📦  Unzipping {f}...")
            with zipfile.ZipFile(os.path.join(download_dir, f), 'r') as z:
                z.extractall(download_dir)
            os.remove(os.path.join(download_dir, f))

    return True


# ─────────────────────────────────────────────
# 3.  ORGANISE APTOS IMAGES INTO CLASS FOLDERS
# ─────────────────────────────────────────────
def organise_aptos(download_dir, out_dir="dataset/organised"):
    import pandas as pd

    # Find CSV label file
    csv_file = None
    for root, _, files in os.walk(download_dir):
        for f in files:
            if f in ("train.csv", "trainLabels.csv"):
                csv_file = os.path.join(root, f)
                break
        if csv_file:
            break

    if not csv_file:
        print("  ❌  Could not find label CSV in downloaded data.")
        return None, None

    df = pd.read_csv(csv_file)
    print(f"\n  📊  Dataset: {len(df)} images, columns: {list(df.columns)}")

    # Detect column names
    id_col    = "id_code"   if "id_code"   in df.columns else df.columns[0]
    label_col = "diagnosis" if "diagnosis" in df.columns else df.columns[1]

    # Find image directory
    img_dir = None
    for root, dirs, files in os.walk(download_dir):
        pngs = [f for f in files if f.endswith(('.png', '.jpg', '.jpeg'))]
        if len(pngs) > 50:
            img_dir = root
            break

    if not img_dir:
        print("  ❌  Could not find image folder.")
        return None, None

    print(f"  🖼️   Found images in: {img_dir}")

    # Create class subdirectories
    train_dir = os.path.join(out_dir, "train")
    val_dir   = os.path.join(out_dir, "val")
    for cls in CLASSES:
        os.makedirs(os.path.join(train_dir, cls), exist_ok=True)
        os.makedirs(os.path.join(val_dir,   cls), exist_ok=True)

    copied = 0
    skipped = 0
    for idx, row in df.iterrows():
        img_id  = str(row[id_col])
        label   = int(row[label_col])
        cls     = LABEL_MAP[label]

        # Find actual image file
        for ext in ['.png', '.jpg', '.jpeg']:
            src = os.path.join(img_dir, img_id + ext)
            if os.path.exists(src):
                # 85% train / 15% val split
                dest_base = train_dir if (idx % 7 != 0) else val_dir
                dest = os.path.join(dest_base, cls, img_id + ext)
                shutil.copy2(src, dest)
                copied += 1
                break
        else:
            skipped += 1

    print(f"  ✅  Organised {copied} images ({skipped} not found)")

    # Print class distribution
    for split, d in [("Train", train_dir), ("Val", val_dir)]:
        counts = {c: len(os.listdir(os.path.join(d, c))) for c in CLASSES}
        print(f"  {split}: {counts}")

    return train_dir, val_dir


# ─────────────────────────────────────────────
# 4.  SYNTHETIC FALLBACK DATA
# ─────────────────────────────────────────────
def create_synthetic_data(num_per_class=120, out_dir="dataset/synthetic"):
    from PIL import Image, ImageDraw
    import random

    print(f"\n🧪  Creating synthetic retinal data ({num_per_class} per class)...")

    def base_eye(severity):
        img = Image.new('RGB', (224, 224), color=(160 + random.randint(-15,15),
                                                   60  + random.randint(-10,10),
                                                   50  + random.randint(-10,10)))
        draw = ImageDraw.Draw(img, 'RGBA')
        # Optic disc
        cx = random.randint(130,160); cy = random.randint(90,120)
        draw.ellipse([cx-12,cy-12,cx+12,cy+12], fill=(220,190,80,255))
        # Vessels
        for _ in range(random.randint(6,12)):
            x,y = random.randint(40,180), random.randint(40,180)
            draw.line([(x,y),(x+random.randint(20,50),y+random.randint(-20,20))],
                      fill=(90,35,18), width=random.randint(1,3))
        # Microaneurysms (increase with severity)
        for _ in range(severity * 5 + random.randint(0,3)):
            x,y = random.randint(40,200), random.randint(40,200)
            r = random.randint(1,3)
            draw.ellipse([x,y,x+r*2,y+r*2], fill=(200-severity*10,50,30,200))
        # Exudates (moderate+)
        if severity >= 2:
            for _ in range(severity * 4):
                x,y = random.randint(40,200), random.randint(40,200)
                draw.ellipse([x,y,x+4,y+4], fill=(220,200,70,180))
        # Haemorrhages (severe)
        if severity == 3:
            for _ in range(random.randint(8,15)):
                x,y = random.randint(30,210), random.randint(30,210)
                r = random.randint(3,7)
                draw.ellipse([x,y,x+r*2,y+r*2], fill=(170,20,10,210))
        return img

    train_dir = os.path.join(out_dir, "train")
    val_dir   = os.path.join(out_dir, "val")
    for cls in CLASSES:
        os.makedirs(os.path.join(train_dir, cls), exist_ok=True)
        os.makedirs(os.path.join(val_dir,   cls), exist_ok=True)

    for sev, cls in enumerate(CLASSES):
        for i in range(num_per_class):
            img = base_eye(sev)
            split = "train" if i < int(num_per_class * 0.85) else "val"
            img.save(os.path.join(out_dir, split, cls, f"img_{i:04d}.jpg"), quality=90)

    total = num_per_class * 4
    print(f"  ✅  Created {total} synthetic images  (4 classes × {num_per_class})")
    return train_dir, val_dir


# ─────────────────────────────────────────────
# 5.  BUILD MODEL
# ─────────────────────────────────────────────
def build_model():
    import tensorflow as tf
    from tensorflow.keras.applications import MobileNetV3Small
    from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, BatchNormalization, Input
    from tensorflow.keras.models import Model
    from tensorflow.keras.optimizers import Adam

    print("\n🏗️   Building MobileNetV3Small model...")

    base = MobileNetV3Small(input_shape=(IMG_SIZE, IMG_SIZE, 3),
                            include_top=False, weights='imagenet')
    base.trainable = False  # freeze base initially

    inp = Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    x   = base(inp, training=False)
    x   = GlobalAveragePooling2D()(x)
    x   = BatchNormalization()(x)
    x   = Dropout(0.4)(x)
    x   = Dense(256, activation='relu')(x)
    x   = BatchNormalization()(x)
    x   = Dropout(0.3)(x)
    x   = Dense(128, activation='relu')(x)
    out = Dense(4, activation='softmax')(x)

    model = Model(inp, out)
    model.compile(optimizer=Adam(LEARNING_RATE),
                  loss='categorical_crossentropy',
                  metrics=['accuracy'])

    print(f"  ✅  Parameters: {model.count_params():,}")
    return model, base


# ─────────────────────────────────────────────
# 6.  TRAIN
# ─────────────────────────────────────────────
def train(model, base_model, train_dir, val_dir):
    import tensorflow as tf
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau

    print(f"\n🚀  Starting training  ({EPOCHS} epochs, batch={BATCH_SIZE})")

    aug = ImageDataGenerator(
        rescale=1./255,
        rotation_range=30,
        zoom_range=0.25,
        horizontal_flip=True,
        vertical_flip=True,
        brightness_range=[0.7, 1.3],
        shear_range=0.1,
        fill_mode='nearest'
    )
    val_gen = ImageDataGenerator(rescale=1./255)

    train_flow = aug.flow_from_directory(train_dir,
        target_size=(IMG_SIZE, IMG_SIZE), batch_size=BATCH_SIZE,
        class_mode='categorical', shuffle=True)

    val_flow = val_gen.flow_from_directory(val_dir,
        target_size=(IMG_SIZE, IMG_SIZE), batch_size=BATCH_SIZE,
        class_mode='categorical', shuffle=False)

    os.makedirs("models", exist_ok=True)
    callbacks = [
        ModelCheckpoint(MODEL_SAVE, monitor='val_accuracy',
                        save_best_only=True, verbose=1),
        EarlyStopping(monitor='val_loss', patience=6,
                      restore_best_weights=True, verbose=1),
        ReduceLROnPlateau(monitor='val_loss', factor=0.4,
                          patience=3, min_lr=1e-6, verbose=1)
    ]

    # Phase 1: Train head only
    print("\n  📌 Phase 1: Training classification head (base frozen)...")
    history1 = model.fit(train_flow, epochs=EPOCHS // 2,
                         validation_data=val_flow, callbacks=callbacks, verbose=1)

    # Phase 2: Fine-tune top layers of base
    print("\n  📌 Phase 2: Fine-tuning top 30 layers of MobileNetV3...")
    base_model.trainable = True
    for layer in base_model.layers[:-30]:
        layer.trainable = False

    model.compile(optimizer=tf.keras.optimizers.Adam(LEARNING_RATE / 10),
                  loss='categorical_crossentropy', metrics=['accuracy'])

    history2 = model.fit(train_flow, epochs=EPOCHS,
                         validation_data=val_flow, callbacks=callbacks, verbose=1)

    return history1, history2


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == '__main__':
    use_synthetic = '--synthetic' in sys.argv

    print("\n" + "="*60)
    print("  RetinalAI — Dataset Download + Model Training")
    print("="*60)

    if use_synthetic:
        print("\n  Mode: SYNTHETIC DATA")
        train_dir, val_dir = create_synthetic_data(num_per_class=150)
    else:
        if not check_kaggle_credentials():
            sys.exit(1)
        ok = download_aptos(DOWNLOAD_DIR)
        if not ok:
            sys.exit(1)
        train_dir, val_dir = organise_aptos(DOWNLOAD_DIR)
        if not train_dir:
            sys.exit(1)

    model, base_model = build_model()
    train(model, base_model, train_dir, val_dir)

    print(f"\n✅  Model saved → {MODEL_SAVE}")
    print("   Restart app.py — it will auto-load the trained model.")
    print("="*60)
