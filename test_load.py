import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import EfficientNetB3

print("TF Version:", tf.__version__)

path = 'models/best_aptos_model.h5'
try:
    print("Trying load_model directly...")
    model = tf.keras.models.load_model(path, compile=False)
    print("Success load_model!")
except Exception as e:
    print("load_model failed:", e)

try:
    print("Trying Sequential with build + load_weights...")
    base_model = EfficientNetB3(weights=None, include_top=False, input_shape=(300, 300, 3))
    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dropout(0.5),
        layers.Dense(512, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        layers.Dense(5, activation='softmax')
    ])
    model.build((None, 300, 300, 3))
    model.load_weights(path)
    print("Success Sequential!")
except Exception as e:
    print("Sequential load_weights failed:", e)

try:
    print("Trying Sequential with by_name=True...")
    model.load_weights(path, by_name=True)
    print("Success by_name!")
except Exception as e:
    print("by_name failed:", e)
