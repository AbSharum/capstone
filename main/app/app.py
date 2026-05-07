import base64
import io
import os

from PIL import Image
from flask import Flask, jsonify, request
from ultralytics import YOLO

app = Flask(__name__)

model = YOLO(os.path.join(os.path.dirname(__file__), 'best.pt'))


@app.route('/detect', methods=['POST'])
def detect():
    data = request.json.get('image', '')
    _, encoded = data.split(',', 1)
    img = Image.open(io.BytesIO(base64.b64decode(encoded)))
    results = model(img, verbose=False)[0]
    detections = [
        {'label': results.names[int(box.cls)], 'confidence': round(float(box.conf), 2)}
        for box in results.boxes
    ]
    return jsonify({'detections': detections})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
