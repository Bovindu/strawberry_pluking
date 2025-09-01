import cv2
import numpy as np
from config import frame_socket, model

def yolo_loop():
    while True:
        frame_data = frame_socket.recv()
        arr = np.frombuffer(frame_data, dtype=np.uint8)
        frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)

        results = model.predict(frame, imgsz=640, conf=0.5, verbose=False)
        detections = []
        for box in results[0].boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            detections.append({
                "label": model.names[int(box.cls)],
                "confidence": float(box.conf),
                "bbox": [x1, y1, x2, y2]
            })

        frame_socket.send_json(detections)
