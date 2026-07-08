import cv2
import os
from datetime import datetime

def save_snapshot(image_crop, plate_text):
    """
    Saves the cropped license plate image to the static folder
    so it can be served by Flask in the UI.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{plate_text}.jpg"
    filepath = os.path.join("static", "snapshots", filename)
    
    cv2.imwrite(filepath, image_crop)
    
    # Return the relative path so the HTML template can load it easily
    return f"snapshots/{filename}"

def draw_detections(frame, detections):
    """
    Draws green bounding boxes and labels onto the frame.
    Separated here to keep the detector logic clean.
    """
    for det in detections:
        x1, y1, x2, y2 = det['bbox']
        text = det['text']
        conf = det['conf']
        
        # Draw Green Box
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
        
        # Prepare label
        label = f"{text} ({conf:.2f})"
        
        # Add background rectangle for text to make it readable
        (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.rectangle(frame, (x1, y1 - 25), (x1 + w, y1), (0, 255, 0), -1)
        
        # Add Text
        cv2.putText(frame, label, (x1, y1 - 5), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
                    
    return frame