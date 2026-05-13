"""
AI Model Management
Diabetic Retinopathy Detection — Custom CNN + Grad-CAM
"""

import os
import numpy as np
from PIL import Image
import warnings
warnings.filterwarnings('ignore')

# Try to import TensorFlow, but fall back to demo mode if unavailable
try:
    import tensorflow as tf
    from tensorflow.keras.layers import (Dense, GlobalAveragePooling2D,
                                         Dropout, BatchNormalization, Input)
    from tensorflow.keras.models import Model, load_model
    TENSORFLOW_AVAILABLE = True
except (ImportError, RuntimeError) as e:
    print(f"TensorFlow not available: {e}")
    print("Using demo mode with heuristic predictions")
    TENSORFLOW_AVAILABLE = False


class DRModel:
    """
    Diabetic Retinopathy Detection Model.
    Loads the custom 4-block CNN (128x128 input, rescale=1./255).
    Falls back to a heuristic demo mode when no model file is found
    or when TensorFlow is unavailable.
    Includes Grad-CAM for visual explainability.
    """

    def __init__(self, model_path=None):
        # Must match quick_train.py / image_processor.py
        self.input_size = (128, 128)
        self.num_classes = 4  # No DR, Mild, Moderate, Severe
        self.demo_mode = not TENSORFLOW_AVAILABLE

        if TENSORFLOW_AVAILABLE:
            search_paths = [
                model_path,
                'models/dr_model_trained.h5',
                'models/dr_model.h5',
            ]
            model_loaded = False
            for path in search_paths:
                if path and os.path.exists(path):
                    try:
                        self.model = load_model(path, compile=False)
                        self.model.compile(
                            optimizer='adam',
                            loss='categorical_crossentropy',
                            metrics=['accuracy']
                        )
                        print(f"Model loaded from {path}")
                        self.demo_mode = False
                        model_loaded = True
                        break
                    except Exception as e:
                        print(f"Could not load model from {path}: {e}")

            if not model_loaded:
                print("No trained model found — using heuristic demo mode")
                self.model = None
                self.demo_mode = True
        else:
            print("TensorFlow unavailable — using heuristic demo mode")
            self.model = None

    # ------------------------------------------------------------------
    # Prediction
    # ------------------------------------------------------------------
    def predict(self, image):
        """
        Predict DR stage and per-class confidence scores.

        Args:
            image: Preprocessed numpy array (128, 128, 3), values 0-1.
        Returns:
            (predicted_class: int, confidence_scores: ndarray shape (4,))
        """
        if self.demo_mode or self.model is None:
            # Image is already 0-1 float — use channel stats as heuristic
            red_channel   = image[:, :, 0]
            green_channel = image[:, :, 1]
            blue_channel  = image[:, :, 2]

            red_std     = float(np.std(red_channel))
            contrast    = float((np.std(red_channel) +
                                 np.std(green_channel) +
                                 np.std(blue_channel)) / 3.0)
            brightness  = float(np.mean(image))
            dark_pixels = float(np.mean(image < 0.1))

            disease_score = (red_std * 0.35 + contrast * 0.25 +
                             dark_pixels * 0.25 + (1 - brightness) * 0.15)
            disease_score = float(np.clip(disease_score, 0.0, 1.0))

            if disease_score < 0.2:
                confidence_scores = np.array([0.90, 0.07, 0.02, 0.01])
            elif disease_score < 0.4:
                confidence_scores = np.array([0.15, 0.70, 0.12, 0.03])
            elif disease_score < 0.6:
                confidence_scores = np.array([0.05, 0.20, 0.65, 0.10])
            else:
                confidence_scores = np.array([0.01, 0.05, 0.25, 0.69])

            return int(np.argmax(confidence_scores)), confidence_scores

        image_batch = np.expand_dims(image, axis=0)
        predictions = self.model.predict(image_batch, verbose=0)
        confidence_scores = predictions[0]
        return int(np.argmax(confidence_scores)), confidence_scores

    # ------------------------------------------------------------------
    # Grad-CAM
    # ------------------------------------------------------------------
    def generate_gradcam(self, image, layer_name=None):
        """
        Generate Grad-CAM heatmap for visual explainability.

        Builds a Functional sub-model by tracing through each layer with a
        fresh Input tensor, which works correctly for both Sequential and
        Functional Keras models (avoids the 'never been called' error).

        Args:
            image:      Preprocessed image (128, 128, 3), values 0-1.
            layer_name: Name of Conv2D layer to use. Auto-detects last
                        Conv2D layer when None.
        Returns:
            heatmap: uint8 ndarray shape (128, 128), values 0-255.
        """
        h, w = image.shape[:2]

        # --- Fallback radial heatmap ---
        if self.demo_mode or self.model is None or not TENSORFLOW_AVAILABLE:
            y_idx, x_idx = np.ogrid[:h, :w]
            dist = np.sqrt((x_idx - w // 2) ** 2 + (y_idx - h // 2) ** 2)
            return (255 * (1 - dist / dist.max())).astype(np.uint8)

        image_batch = np.expand_dims(image, axis=0).astype(np.float32)

        try:
            # Auto-detect last Conv2D if not specified
            if layer_name is None:
                conv_names = [l.name for l in self.model.layers
                              if 'conv2d' in l.name.lower()]
                if not conv_names:
                    raise ValueError("No Conv2D layers found in model")
                layer_name = conv_names[-1]

            # Build a Functional sub-model by tracing layer-by-layer.
            # This avoids accessing model.inputs before the Sequential model
            # has been called (which raises "never been called" errors).
            inp = tf.keras.Input(shape=(h, w, 3))
            x = inp
            conv_out_tensor = None
            for layer in self.model.layers:
                x = layer(x)
                if layer.name == layer_name:
                    conv_out_tensor = x

            if conv_out_tensor is None:
                raise ValueError(f"Layer '{layer_name}' not found in model")

            grad_model = Model(inputs=inp, outputs=[conv_out_tensor, x])

            with tf.GradientTape() as tape:
                conv_outputs, preds = grad_model(image_batch)
                tape.watch(conv_outputs)
                cls = int(tf.argmax(preds[0]))
                class_score = preds[:, cls]

            grads       = tape.gradient(class_score, conv_outputs)  # (1,fH,fW,C)
            pooled      = tf.reduce_mean(grads, axis=(0, 1, 2))     # (C,)

            # Weighted sum of activation maps
            acts        = conv_outputs[0].numpy()                   # (fH,fW,C)
            weighted    = acts @ pooled.numpy()                     # (fH,fW)

            # ReLU + normalise to [0, 255]
            weighted    = np.maximum(weighted, 0)
            peak        = weighted.max()
            if peak > 0:
                weighted = weighted / peak
            heatmap_small = (weighted * 255).astype(np.uint8)

            # Resize 2D heatmap to original spatial size using PIL
            # (PIL cannot handle (H,W,1) uint8 — use fromarray on 2D directly)
            heatmap_resized = np.array(
                Image.fromarray(heatmap_small).resize(
                    (w, h), Image.Resampling.LANCZOS
                )
            )
            return heatmap_resized

        except Exception as e:
            print(f"Grad-CAM error ({layer_name}): {e}")
            return np.full((h, w), 127, dtype=np.uint8)
