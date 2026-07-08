# Smart ALPR System (Vehicle Detection & License Plate Recognition)

A real-time, cross-platform Automatic License Plate Recognition (ALPR) system built with **Python, Flask, YOLOv8, and EasyOCR**. It provides a sleek, dark-mode, glassmorphic dashboard for monitoring live cameras or uploaded video feeds with instantaneous OCR logging and snapshot archiving.

---

## 🚀 Features
- **Accurate Vehicle Detection**: Powered by Ultralytics YOLOv8.
- **Robust License Plate OCR**: Pre-processed with bilateral filtering and heavily refined using EasyOCR (allowing strict alphanumeric prediction and spatial heuristic filters).
- **Cross-Platform**: Automatically leverages advanced hardware if available (CUDA on Windows/Linux, MPS on Apple Silicon Mac), falling back to CPU intelligently without crashing.
- **Live Dark-Mode Dashboard**: Sleek futuristic UI with real-time video streaming, auto-syncing logs, and an archive database.

---

## ⚙️ Installation & Setup (Cross-Platform)

Follow these instructions based on your operating system.

### Prerequisites
- Python 3.8 to 3.11 installed.
- Git installed.

### 1. Clone the Repository
```bash
git clone https://github.com/treedevelopers-tech/vehicle_detection_system.git
cd vehicle_detection_system
```

### 2. Create a Virtual Environment

**On Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

**On macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

*(Note: Never transfer virtual environment folders between different operating systems. Always create a fresh one locally!)*

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

*(This will install Flask, OpenCV, Ultralytics YOLO, EasyOCR, and necessary Python data libraries).*

---

## 💻 Running the Application

Once the virtual environment is active and dependencies are installed, start the Flask server:

```bash
python app.py
```

The system will initialize local settings and start the web application. Open your web browser and navigate to:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🛠️ Usage Guide

1. **Dashboard Interface**: 
   - **Analyze Video**: Choose an `.mp4` or other video file from your computer and select the gate name.
   - **Live Camera**: Select a gate and start your computer's built-in webcam or connected CCTV feed.
2. **System Logs**: As vehicles pass, the right panel will auto-populate with snapshots and the recognized license plate text.
3. **Database Archive**: Click **View History** in the top navigation bar to search through past records of detected plates.

---

## 🗃️ Project Structure

- `app.py`: Main Flask application router and continuous video streamer.
- `detector.py`: Links YOLO detections with the OCR pipeline.
- `ocr_reader.py`: EasyOCR logic and noise-cancellation heuristics.
- `database.py`: SQLite3 logging and historical retrieval logic.
- `train_local.py`: Script to train or fine-tune YOLO models on local datasets.
- `templates/`: Contains HTML files featuring the new dark-glassmorphic styling.
- `vehicle_logs.db`: SQLite database storing detection history.

---

## 📝 License
Proprietary / Managed by TreeDevelopers Tech.
