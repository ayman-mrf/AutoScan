
import tensorflow as tf
import numpy as np
from PIL import Image

class Predictor:
    def __init__(self, model_path='model.h5'):
        self.model = tf.keras.models.load_model(model_path)
        self.classes = ['Benin', 'Malin', 'Normal']
        self.img_size = 224
        
    def predict(self, image_bytes):
        img = Image.open(image_bytes).convert('RGB')
        img = img.resize((self.img_size, self.img_size))
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        
        predictions = self.model.predict(img_array, verbose=0)[0]
        classe_idx = np.argmax(predictions)
        confiance = predictions[classe_idx] * 100
        
        return {
            'diagnostic': self.classes[classe_idx],
            'confiance': round(confiance, 1),
            'probabilites': {
                self.classes[i]: round(float(predictions[i] * 100), 1)
                for i in range(3)
            }
        }
