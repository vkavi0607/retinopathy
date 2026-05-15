import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB3
from tensorflow.keras import layers, models
from PIL import Image

print("Building model...")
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
model.load_weights('models/best_aptos_model.h5')
print("Model loaded!")

dr_stages = ['No DR', 'Mild', 'Moderate', 'Severe', 'Proliferative DR']

def test_image(img_path):
    print(f"\n--- Testing: {img_path} ---")
    img = Image.open(img_path).resize((300, 300)).convert('RGB')
    img_arr = np.array(img).astype(np.float32)
    img_arr = np.expand_dims(img_arr, 0)
    
    p255 = model.predict(img_arr, verbose=0)[0]
    p1 = model.predict(img_arr / 255.0, verbose=0)[0]
    
    print(f"Scores [0, 255]: {[round(float(s), 2) for s in p255]} -> {dr_stages[np.argmax(p255)]}")
    print(f"Scores [0, 1]  : {[round(float(s), 2) for s in p1]} -> {dr_stages[np.argmax(p1)]}")

test_image('dataset/retinal_mild_dr.jpg')
test_image('dataset/retinal_moderate_dr.jpg')
test_image('dataset/eye_image.png')

