import cv2
import os
from ultralytics import YOLO
from ocr_reader import extract_plate_text
from database import can_log_vehicle, log_vehicle
from utils import save_snapshot, draw_detections

class VehicleDetector:
    def __init__(self):
        model_path = os.path.join("models", "yolo_plate_model.pt")
        if not os.path.exists(model_path):
            model_path = "yolov8n.pt" 
            
        self.model = YOLO(model_path)
        self.last_detections = []

    def process_frame(self, frame, frame_count, gate_name, session_id):
        if frame_count % 3 == 0:
            self.last_detections = []
            
            results = self.model(frame, conf=0.4, verbose=False)
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    confidence = float(box.conf[0])
                    
                    h, w = frame.shape[:2]
                    x1, y1 = max(0, x1), max(0, y1)
                    x2, y2 = min(w, x2), min(h, y2)
                    
                    plate_crop = frame[y1:y2, x1:x2]
                    
                    if plate_crop.size == 0:
                        continue
                        
                    plate_text = extract_plate_text(plate_crop)
                    
                    if plate_text and len(plate_text) >= 4: 
                        
                        # Pass session_id to check duplicates
                        if can_log_vehicle(plate_text, session_id):
                            snapshot_path = save_snapshot(plate_crop, plate_text)
                            # Log with gate and session
                            log_vehicle(plate_text, snapshot_path, gate_name, session_id)
                            
                        self.last_detections.append({
                            'bbox': (x1, y1, x2, y2),
                            'text': plate_text,
                            'conf': confidence
                        })

        frame = draw_detections(frame, self.last_detections)
        return frame