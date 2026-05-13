"""
RetinalAI - MobileNetV3 Training Script
Diabetic Retinopathy Detection - 4 Class Classification
Target: 95%+ Train & Validation Accuracy
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV3Small
from tensorflow.keras.layers import (
    GlobalAveragePooling2D, Dense, Dropout, BatchNormalization, Input
)
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import (
    ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, CSVLogger
)
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import json
from datetime import datetime

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
IMG_SIZE     = 224
BATCH_SIZE   = 32
EPOCHS       = 50
LR_INITIAL   = 1e-4
LR_FINE_TUNE = 1e-5
NUM_CLASSES  = 4
SEED         = 42

CLASS_NAMES  = ['No DR', 'Mild', 'Moderate', 'Severe']

TRAIN_DIR    = 'dataset/train'
VAL_DIR      = 'dataset/val'
MODEL_DIR    = 'models'
LOG_DIR      = 'docs'

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(LOG_DIR,   exist_ok=True)

tf.random.set_seed(SEED)
np.random.seed(SEED)


# ─────────────────────────────────────────────
# DATA GENERATORS  (heavy augmentation on train)
# ─────────────────────────────────────────────
def build_generators():
    train_datagen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=30,
        width_shift_range=0.15,
        height_shift_range=0.15,
        shear_range=0.15,
        zoom_range=0.2,
        horizontal_flip=True,
        vertical_flip=True,
        brightness_range=[0.8, 1.2],
        fill_mode='nearest'
    )

    val_datagen = ImageDataGenerator(rescale=1.0 / 255)

    train_gen = train_datagen.flow_from_directory(
        TRAIN_DIR,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        classes=CLASS_NAMES,
        shuffle=True,
        seed=SEED
    )

    val_gen = val_datagen.flow_from_directory(
        VAL_DIR,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        classes=CLASS_NAMES,
        shuffle=False
    )

    return train_gen, val_gen


# ─────────────────────────────────────────────
# MODEL  (MobileNetV3Small + custom head)
# ─────────────────────────────────────────────
def build_model(trainable_base=False):
    inputs = Input(shape=(IMG_SIZE, IMG_SIZE, 3))

    base = MobileNetV3Small(
        input_tensor=inputs,
        include_top=False,
        weights='imagenet',
        include_preprocessing=False
    )
    base.trainable = trainable_base

    x = base.output
    x = GlobalAveragePooling2D()(x)
    x = BatchNormalization()(x)
    x = Dense(256, activation='relu')(x)
    x = Dropout(0.4)(x)
    x = Dense(128, activation='relu')(x)
    x = Dropout(0.3)(x)
    outputs = Dense(NUM_CLASSES, activation='softmax')(x)

    model = Model(inputs, outputs)
    return model, base


# ─────────────────────────────────────────────
# CALLBACKS
# ─────────────────────────────────────────────
def get_callbacks(phase: str):
    return [
        ModelCheckpoint(
            filepath=os.path.join(MODEL_DIR, f'dr_model_{phase}_best.keras'),
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        ),
        EarlyStopping(
            monitor='val_accuracy',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=4,
            min_lr=1e-7,
            verbose=1
        ),
        CSVLogger(
            os.path.join(LOG_DIR, f'training_log_{phase}.csv'),
            append=False
        )
    ]


# ─────────────────────────────────────────────
# PLOT HELPERS
# ─────────────────────────────────────────────
def plot_history(history, phase):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Accuracy
    axes[0].plot(history.history['accuracy'],     label='Train Acc',  color='#06b6d4', lw=2)
    axes[0].plot(history.history['val_accuracy'], label='Val Acc',    color='#10b981', lw=2, linestyle='--')
    axes[0].set_title(f'[{phase}] Accuracy', fontsize=14)
    axes[0].set_xlabel('Epoch'); axes[0].set_ylabel('Accuracy')
    axes[0].legend(); axes[0].grid(alpha=0.3)
    axes[0].set_ylim([0, 1])

    # Loss
    axes[1].plot(history.history['loss'],     label='Train Loss', color='#f59e0b', lw=2)
    axes[1].plot(history.history['val_loss'], label='Val Loss',   color='#ef4444', lw=2, linestyle='--')
    axes[1].set_title(f'[{phase}] Loss', fontsize=14)
    axes[1].set_xlabel('Epoch'); axes[1].set_ylabel('Loss')
    axes[1].legend(); axes[1].grid(alpha=0.3)

    plt.tight_layout()
    path = os.path.join(LOG_DIR, f'training_curves_{phase}.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  Saved plot → {path}")


def plot_confusion_matrix(y_true, y_pred, title='Confusion Matrix'):
    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(8, 7))
    sns.heatmap(
        cm, annot=True, fmt='d', cmap='Blues',
        xticklabels=CLASS_NAMES, yticklabels=CLASS_NAMES,
        ax=ax
    )
    ax.set_xlabel('Predicted', fontsize=12)
    ax.set_ylabel('Actual', fontsize=12)
    ax.set_title(title, fontsize=14)
    plt.tight_layout()
    path = os.path.join(LOG_DIR, 'confusion_matrix.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  Saved confusion matrix → {path}")
    return cm


# ─────────────────────────────────────────────
# EVALUATE & SAVE METRICS
# ─────────────────────────────────────────────
def evaluate_and_save(model, val_gen, history_phase1, history_phase2=None):
    print("\n" + "="*60)
    print("  FINAL EVALUATION")
    print("="*60)

    val_gen.reset()
    val_loss, val_acc = model.evaluate(val_gen, verbose=1)
    print(f"\n  Val Loss     : {val_loss:.4f}")
    print(f"  Val Accuracy : {val_acc*100:.2f}%")

    # Predictions
    val_gen.reset()
    y_pred_prob = model.predict(val_gen, verbose=1)
    y_pred      = np.argmax(y_pred_prob, axis=1)
    y_true      = val_gen.classes

    # Classification report
    report = classification_report(y_true, y_pred, target_names=CLASS_NAMES, output_dict=True)
    print("\n  Classification Report:")
    print(classification_report(y_true, y_pred, target_names=CLASS_NAMES))

    # Confusion matrix
    cm = plot_confusion_matrix(y_true, y_pred)

    # Best metrics from history
    best_train_acc = max(history_phase1.history['accuracy'])
    best_val_acc   = max(history_phase1.history['val_accuracy'])
    if history_phase2:
        best_train_acc = max(best_train_acc, max(history_phase2.history['accuracy']))
        best_val_acc   = max(best_val_acc,   max(history_phase2.history['val_accuracy']))

    metrics = {
        "generated_at":        datetime.now().isoformat(),
        "model":               "MobileNetV3Small",
        "dataset":             "APTOS / EyePACS",
        "num_classes":         NUM_CLASSES,
        "class_names":         CLASS_NAMES,
        "image_size":          IMG_SIZE,
        "best_train_accuracy": round(best_train_acc * 100, 2),
        "best_val_accuracy":   round(best_val_acc   * 100, 2),
        "final_val_accuracy":  round(val_acc  * 100, 2),
        "final_val_loss":      round(val_loss, 4),
        "per_class_metrics": {
            cls: {
                "precision": round(report[cls]['precision'] * 100, 2),
                "recall":    round(report[cls]['recall']    * 100, 2),
                "f1_score":  round(report[cls]['f1-score']  * 100, 2),
                "support":   report[cls]['support']
            }
            for cls in CLASS_NAMES
        },
        "confusion_matrix": cm.tolist()
    }

    metrics_path = os.path.join(LOG_DIR, 'model_metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"\n  Saved metrics → {metrics_path}")

    return metrics


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    print("="*60)
    print("  RetinalAI - MobileNetV3 Training")
    print("  Target: 95%+ Train & Validation Accuracy")
    print("="*60)

    train_gen, val_gen = build_generators()
    print(f"\n  Train samples : {train_gen.samples}")
    print(f"  Val   samples : {val_gen.samples}")
    print(f"  Classes       : {train_gen.class_indices}")

    # ── Phase 1: Train head only (frozen base) ──────────────
    print("\n[Phase 1] Training custom head (base frozen)...")
    model, base = build_model(trainable_base=False)
    model.compile(
        optimizer=Adam(LR_INITIAL),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    model.summary()

    history1 = model.fit(
        train_gen,
        epochs=EPOCHS,
        validation_data=val_gen,
        callbacks=get_callbacks('phase1'),
        verbose=1
    )
    plot_history(history1, 'phase1')

    # ── Phase 2: Fine-tune last 30 layers ───────────────────
    print("\n[Phase 2] Fine-tuning last 30 layers of base model...")
    base.trainable = True
    for layer in base.layers[:-30]:
        layer.trainable = False

    model.compile(
        optimizer=Adam(LR_FINE_TUNE),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )

    history2 = model.fit(
        train_gen,
        epochs=30,
        validation_data=val_gen,
        callbacks=get_callbacks('phase2'),
        verbose=1
    )
    plot_history(history2, 'phase2')

    # ── Save final model ────────────────────────────────────
    final_path = os.path.join(MODEL_DIR, 'dr_mobilenetv3_final.keras')
    model.save(final_path)
    print(f"\n  Saved final model → {final_path}")

    # ── Evaluate ────────────────────────────────────────────
    metrics = evaluate_and_save(model, val_gen, history1, history2)

    # ── Summary ─────────────────────────────────────────────
    print("\n" + "="*60)
    print("  TRAINING COMPLETE")
    print("="*60)
    print(f"  Best Train Accuracy : {metrics['best_train_accuracy']}%")
    print(f"  Best Val  Accuracy  : {metrics['best_val_accuracy']}%")
    print(f"  Final Val Accuracy  : {metrics['final_val_accuracy']}%")
    print("="*60)

    if metrics['best_val_accuracy'] >= 95.0:
        print("  ✅ TARGET ACHIEVED: 95%+ Validation Accuracy!")
    else:
        print("  ⚠ Below 95% — try more epochs or larger dataset.")


if __name__ == '__main__':
    main()
