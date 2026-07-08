import os
from ultralytics import YOLO

def train_model():
    print("Loading YOLOv8n base model...")
    model = YOLO("yolov8n.pt")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    yaml_path = os.path.join(current_dir, "dataset", "data.yaml")
    
    print(f"Using dataset at: {yaml_path}")
    
    # 'device' argument is omitted to let ultralytics auto-select the best device
    # (MPS on Mac, CUDA on Windows with GPU, or CPU otherwise).
    # Also increased batch size to 16 since GPUs can handle much more data at once
    results = model.train(
        data=yaml_path,
        epochs=50,
        imgsz=640,
        batch=16,          
        workers=4,          
        name="local_plate_model"
    )

if __name__ == '__main__':
    from multiprocessing import freeze_support
    freeze_support()
    train_model()