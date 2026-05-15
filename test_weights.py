import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB3
from tensorflow.keras import layers, models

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

w_before = model.layers[0].get_weights()[0].copy()

model.load_weights('models/best_aptos_model.h5')

w_after = model.layers[0].get_weights()[0].copy()

print("Did EfficientNetB3 weights change?", not np.array_equal(w_before, w_after))
print("Mean diff:", np.mean(np.abs(w_before - w_after)))
