import cv2
import easyocr
import re
import numpy as np

# Initialize EasyOCR once globally to avoid reloading the model into memory.
# gpu=False ensures it runs on any standard laptop CPU without crashing.
reader = easyocr.Reader(['en'], gpu=False)

def extract_plate_text(plate_crop):
    """
    Takes an OpenCV image crop, preprocesses it to enhance text visibility,
    and returns the cleaned OCR text.
    """
    # 1. Grayscale for OCR
    gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
    
    # 2. Bilateral filter to denoise but preserve crisp edges of letters
    bfilter = cv2.bilateralFilter(gray, 11, 17, 17)
    
    # 3. Read text using EasyOCR's built-in scaling (mag_ratio) and strict character allowlist
    results = reader.readtext(bfilter, 
                              detail=1, 
                              allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
                              mag_ratio=2)
    
    if not results:
        return None
        
    valid_texts = []
    
    # Process each detected bounding box
    for (bbox, text, prob) in results:
        # [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
        (tl, tr, br, bl) = bbox
        
        height = np.linalg.norm(np.array(tl) - np.array(bl))
        clean_item = re.sub(r'[^A-Z0-9]', '', text.upper())
        
        # Reasonably confident and not empty
        if len(clean_item) > 0 and prob > 0.4:
            valid_texts.append({
                'text': clean_item,
                'height': height,
                'x_pos': tl[0] # The left-most X coordinate
            })
            
    if not valid_texts:
        return None
        
    # Find the maximum height among valid boxes to gauge the "main" plate numbers
    max_height = max(item['height'] for item in valid_texts)
    
    # Filter out tiny texts (like state tags, dealership text) using the 50% relative height heuristic
    prominent_texts = [item for item in valid_texts if item['height'] >= 0.5 * max_height]
    
    # CRITICAL: Sort the surviving text components from Left to Right!
    prominent_texts.sort(key=lambda x: x['x_pos'])
    
    # Combine the properly ordered text
    clean_text = "".join(item['text'] for item in prominent_texts)
    
    if len(clean_text) < 2:
        return None 
        
    return clean_text