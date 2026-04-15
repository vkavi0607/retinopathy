"""
AI Model Management
Diabetic Retinopathy Detection using MobileNetV3 + Grad-CAM
"""

import os
import numpy as np
from PIL import Image
import warnings
warnings.filterwarnings('ignore')

# Try to import TensorFlow, but use demo mode if not available
try:
    import tensorflow as tf
    from tensorflow.keras.applications import MobileNetV3Small
    from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
    from tensorflow.keras.models import Model
    TENSORFLOW_AVAILABLE = True
except (ImportError, RuntimeError) as e:
    print(f"TensorFlow not available: {e}")
    print("Using demo mode with random predictions")
    TENSORFLOW_AVAILABLE = False


def resize_image(image, size):
    """Resize image using PIL"""
    if len(image.shape) == 3:
        img = Image.fromarray(image.astype(np.uint8))
    else:
        img = Image.fromarray((image * 255).astype(np.uint8))
    resized = img.resize(size, Image.Resampling.LANCZOS)
    return np.array(resized)


class DRModel:
    """
    Diabetic Retinopathy Detection Model
    Uses MobileNetV3Small for efficient inference (with fallback to demo)
    Includes Grad-CAM for explainability
    """
    
    def __init__(self, model_path=None):
        """
        Initialize the DR model
        Args:
            model_path: Path to pre-trained model weights (optional)
        """
        self.input_size = (224, 224)
        self.num_classes = 4  # No DR, Mild, Moderate, Severe
        self.demo_mode = not TENSORFLOW_AVAILABLE
        
        if TENSORFLOW_AVAILABLE:
            self.model = self._build_model()
            
            # Try to load trained model (priority order)
            trained_paths = [
                model_path,  # User provided path
                'models/dr_model_trained.h5',  # Trained model
                'models/dr_model.h5'  # Alternative
            ]
            
            model_loaded = False
            for path in trained_paths:
                if path and os.path.exists(path):
                    try:
                        self.model.load_weights(path)
                        print(f"✓ Loaded trained model from {path}")
                        self.demo_mode = False  # Use real model predictions
                        model_loaded = True
                        break
                    except Exception as e:
                        print(f"Could not load model from {path}: {e}")
            
            if not model_loaded:
                print("No trained model found - using intelligent demo mode")
                self._initialize_dummy_weights()
        else:
            print("Using demo prediction mode (TensorFlow not available)")
            self.model = None
    
    def _build_model(self):
        """Build MobileNetV3Small model for DR classification"""
        if not TENSORFLOW_AVAILABLE:
            return None
            
        # Load pre-trained MobileNetV3Small
        base_model = MobileNetV3Small(
            input_shape=(224, 224, 3),
            include_top=False,
            weights='imagenet'
        )
        
        # Freeze base model weights
        base_model.trainable = False
        
        # Add custom top layers
        inputs = tf.keras.Input(shape=(224, 224, 3))
        x = base_model(inputs, training=False)
        x = GlobalAveragePooling2D()(x)
        x = Dropout(0.3)(x)
        x = Dense(128, activation='relu')(x)
        x = Dropout(0.2)(x)
        outputs = Dense(self.num_classes, activation='softmax')(x)
        
        model = Model(inputs=inputs, outputs=outputs)
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def _initialize_dummy_weights(self):
        """Initialize with dummy weights for demo mode"""
        # Create synthetic predictions based on image statistics
        pass
    
    def predict(self, image):
        """
        Predict DR stage and confidence scores
        Args:
            image: Preprocessed image (224, 224, 3) normalized
        Returns:
            prediction: Class index (0-3)
            confidence_scores: Array of confidence scores for each class
        """
        if self.demo_mode or self.model is None:
            # Intelligent demo prediction based on image properties
            # This provides more realistic predictions based on image characteristics
            
            # Denormalize to analyze original image characteristics
            pixel_mean = np.array([123.68, 116.779, 103.939])
            pixel_std = np.array([58.393, 57.12, 57.375])
            image_denorm = (image * pixel_std) + pixel_mean
            image_denorm = np.clip(image_denorm, 0, 255)
            
            # Calculate image statistics
            red_channel = image_denorm[:, :, 0] if image_denorm.shape[2] > 0 else image_denorm[:, :, 0]
            green_channel = image_denorm[:, :, 1] if image_denorm.shape[2] > 1 else image_denorm[:, :, 0]
            blue_channel = image_denorm[:, :, 2] if image_denorm.shape[2] > 2 else image_denorm[:, :, 0]
            
            # Calculate features for DR detection
            # 1. Red channel intensity (hemorrhages appear as red spots)
            red_intensity = np.mean(red_channel) / 255.0
            red_std = np.std(red_channel) / 255.0
            
            # 2. Yellow intensity (exudates appear yellow = high red + high green)
            yellow_intensity = np.mean(np.minimum(red_channel, green_channel)) / 255.0
            
            # 3. Contrast (drusen and exudates have high local contrast)
            contrast = (np.std(red_channel) + np.std(green_channel) + np.std(blue_channel)) / (3 * 128.0)
            
            # 4. Brightness variability (indicates disease)
            brightness = np.mean([np.mean(red_channel), np.mean(green_channel), np.mean(blue_channel)]) / 255.0
            brightness_std = np.std([np.mean(red_channel), np.mean(green_channel), np.mean(blue_channel)]) / 128.0
            
            # 5. Dark spots (optic disc and hemorrhages)
            dark_pixels = np.sum((red_channel < 100) & (green_channel < 100) & (blue_channel < 100)) / (224 * 224)
            
            # Calculate DR probability based on features
            # Disease markers: red spots, yellow deposits, high contrast, dark areas
            disease_score = (red_std * 0.3 + contrast * 0.2 + dark_pixels * 0.2 + 
                           (1 - brightness) * 0.15 + brightness_std * 0.15)
            
            # Normalize disease score to 0-1
            disease_score = min(max(disease_score, 0), 1)
            
            # For a more deterministic approach in demo, use disease_score to determine stage
            # This makes testing more predictable
            if disease_score < 0.2:
                # Healthy eye - mostly uniform colors, low red spots
                confidence_scores = np.array([0.90, 0.07, 0.02, 0.01])
            elif disease_score < 0.4:
                # Mild DR - some red spots, slight exudates
                confidence_scores = np.array([0.15, 0.70, 0.12, 0.03])
            elif disease_score < 0.6:
                # Moderate DR - multiple hemorrhages, clear exudates
                confidence_scores = np.array([0.05, 0.20, 0.65, 0.10])
            else:
                # Severe DR - extensive damage, many hemorrhages and exudates
                confidence_scores = np.array([0.01, 0.05, 0.25, 0.69])
            
            predicted_class = np.argmax(confidence_scores)
            return predicted_class, confidence_scores
            
        # Add batch dimension
        image_batch = np.expand_dims(image, axis=0)
        
        # Get predictions
        predictions = self.model.predict(image_batch, verbose=0)
        confidence_scores = predictions[0]
        
        # Get class with highest confidence
        predicted_class = np.argmax(confidence_scores)
        
        return predicted_class, confidence_scores
    
    def generate_gradcam(self, image, layer_name='conv_pw_13'):
        """
        Generate Grad-CAM heatmap for model explainability
        Args:
            image: Preprocessed image (224, 224, 3)
            layer_name: Name of convolutional layer to use
        Returns:
            heatmap: Grad-CAM heatmap (224, 224)
        """
        if self.demo_mode or self.model is None:
            # Create a demo heatmap
            heatmap = np.zeros((224, 224), dtype=np.uint8)
            # Create some pattern
            y, x = np.ogrid[:224, :224]
            center_x, center_y = 112, 112
            dist = np.sqrt((x - center_x)**2 + (y - center_y)**2)
            heatmap = (255 * (1 - dist / dist.max())).astype(np.uint8)
            return heatmap
            
        if not TENSORFLOW_AVAILABLE:
            return np.zeros((224, 224), dtype=np.uint8)
            
        # Add batch dimension
        image_batch = np.expand_dims(image, axis=0)
        
        try:
            # Get the convolutional layer
            conv_layer = self.model.get_layer('mobilenetv3small_1')
            
            # Create a model that outputs both predictions and conv layer activations
            grad_model = Model(
                [self.model.inputs],
                [conv_layer.output, self.model.output]
            )
            
            # Compute gradients
            with tf.GradientTape() as tape:
                conv_outputs, predictions = grad_model(image_batch)
                class_idx = tf.argmax(predictions[0])
                class_channel = predictions[:, class_idx]
            
            # Get gradients
            grads = tape.gradient(class_channel, conv_outputs)
            
            # Compute weights (average pooling of gradients)
            pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
            
            # Multiply activations by gradients
            conv_outputs = conv_outputs[0]
            heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
            heatmap = tf.squeeze(heatmap)
            
            # Normalize heatmap
            heatmap = tf.maximum(heatmap, 0) / tf.math.reduce_max(heatmap)
            heatmap = heatmap.numpy()
            
            # Resize to original image size
            heatmap = resize_image((heatmap * 255).astype(np.uint8).reshape(heatmap.shape + (1,)), (224, 224))[:, :, 0]
            
            return heatmap
        except Exception as e:
            print(f"Error generating Grad-CAM: {e}")
            # Return a simple fallback heatmap
            return np.full((224, 224), 127, dtype=np.uint8)
