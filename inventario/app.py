from flask import Flask, request, jsonify, send_file, render_template
import tensorflow as tf
import numpy as np
import cv2
from collections import Counter
import os

app = Flask(__name__)

# Cargar modelo y etiquetas
interpreter = tf.lite.Interpreter(model_path="../model/model.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Etiquetas según la tabla
labels = ["cpu", "mesa", "mouse","nada", "pantalla", "silla", "teclado"]

# Diccionario con los códigos (según tabla)
label_codes = {
    "cpu": "CPU",
    "mesa": "Me",
    "mouse": "Mo",
    "nada":"-",
    "pantalla": "Pant",
    "silla": "S",
    "teclado": "T"
}

def clasificar_region(img_region):
    """Clasifica una sección usando el modelo"""
    input_size = tuple(input_details[0]['shape'][1:3])
    img_resized = cv2.resize(img_region, input_size)
    input_data = np.expand_dims(img_resized.astype(np.float32), axis=0)
    interpreter.set_tensor(input_details[0]['index'], input_data)
    interpreter.invoke()
    output_data = interpreter.get_tensor(output_details[0]['index'])[0]
    clase = np.argmax(output_data)
    prob = np.max(output_data)
    return labels[clase], prob

def detectar_y_contar(imagen_path, step=64, threshold=0.8):
    """Divide la imagen, clasifica cada región y genera una imagen con objetos numerados"""
    img = cv2.imread(imagen_path)
    target_size = (384, 384)
    h, w, _ = img.shape
    img = cv2.resize(img, target_size)
    conteo = Counter()

    for y in range(0, h, step):
        for x in range(0, w, step):
            region = img[y:y+step, x:x+step]
            if region.shape[0] != step or region.shape[1] != step:
                continue
            clase, prob = clasificar_region(region)
            if prob > threshold:
                conteo[clase] += 1
                code = label_codes[clase]
                cv2.rectangle(img, (x, y), (x+step, y+step), (255, 0, 0), 2)
                cv2.putText(img, str(code), (x+7, y+12),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    salida_path = "static/resultado.jpg"
    cv2.imwrite(salida_path, img)
    return conteo, salida_path

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/procesar', methods=['POST'])
def procesar():
    imagen = request.files['imagen']
    imagen_path = "static/input.jpg"
    imagen.save(imagen_path)
    
    conteo, salida = detectar_y_contar(imagen_path)
    return jsonify({
        "resultado": dict(conteo),
        "imagen_procesada": salida
    })

@app.route('/imagen_procesada')
def imagen_procesada():
    return send_file("static/resultado.jpg", mimetype='image/jpeg')

if __name__ == '__main__':
    os.makedirs("static", exist_ok=True)
    app.run(host="0.0.0.0", port=5000)