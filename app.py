from flask import Flask, request, jsonify
from ultralytics import YOLO
from PIL import Image
import io
import base64
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
model = YOLO('yolov8n.pt')  # You can use yolov8s.pt for better accuracy

@app.route('/detect', methods=['POST'])
def detect():
    data = request.json
    img_data = data['image'].split(',')[1]  # Remove data:image/...;base64,
    img_bytes = base64.b64decode(img_data)
    img = Image.open(io.BytesIO(img_bytes)).convert('RGB')
    results = model(img)
    detections = []
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            if model.names[cls] == 'person':
                x1, y1, x2, y2 = map(float, box.xyxy[0])
                detections.append({
                    'label': model.names[cls],
                    'bbox': [x1, y1, x2, y2],
                    'confidence': float(box.conf[0])
                })
    return jsonify({'detections': detections})

if __name__ == '__main__':
    app.run(debug=True)