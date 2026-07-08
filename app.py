import os
import cv2
import uuid
from flask import Flask, render_template, Response, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename

from detector import VehicleDetector
from database import setup_db, get_logs_by_session
from database import setup_db, get_logs_by_session, get_full_history

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

os.makedirs('uploads', exist_ok=True)
os.makedirs(os.path.join('static', 'snapshots'), exist_ok=True)
os.makedirs('models', exist_ok=True)

setup_db()
detector = VehicleDetector()

@app.route('/')
def index():
    # Grab URL parameters if a session is active
    source = request.args.get('source')
    filename = request.args.get('filename')
    gate = request.args.get('gate')
    session_id = request.args.get('session')
    
    return render_template('index.html', 
                           source=source, 
                           filename=filename, 
                           gate=gate, 
                           session_id=session_id)

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'video_file' not in request.files:
        return redirect(request.url)
    
    file = request.files['video_file']
    gate_name = request.form.get('gate_name', 'Main Gate')
    
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Generate a unique session ID for this video run
        session_id = str(uuid.uuid4())[:8]
        return redirect(url_for('index', source='video', filename=filename, gate=gate_name, session=session_id))
    
    return redirect(url_for('index'))

@app.route('/start_live', methods=['POST'])
def start_live():
    gate_name = request.form.get('gate_name', 'Main Gate')
    session_id = str(uuid.uuid4())[:8]
    return redirect(url_for('index', source='live', gate=gate_name, session=session_id))

@app.route('/stop')
def stop_feed():
    # Simply redirects to home without session params, closing the stream
    return redirect(url_for('index'))

def generate_frames(source_type, gate_name, session_id, filename=None):
    if source_type == 'live':
        # Handles Mac/Windows native camera
        cap = cv2.VideoCapture(0)
    else:
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"Error: Could not open video source {source_type}. Check permissions or file path.")
        return

    frame_count = 0
    
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Finished reading feed or lost stream.")
            break
            
        frame_count += 1
        
        # Pass the gate and session to the detector
        processed_frame = detector.process_frame(frame, frame_count, gate_name, session_id)
        
        ret, buffer = cv2.imencode('.jpg', processed_frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
               
    cap.release()

@app.route('/video_feed/<source_type>/<gate_name>/<session_id>', defaults={'filename': 'none'})
@app.route('/video_feed/<source_type>/<gate_name>/<session_id>/<filename>')
def video_feed(source_type, gate_name, session_id, filename):
    return Response(generate_frames(source_type, gate_name, session_id, filename),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/logs/<session_id>')
def api_logs(session_id):
    # Only fetch logs for the requested session ID
    logs = get_logs_by_session(session_id)
    return jsonify(logs)

@app.route('/history')
def history():
    # Fetch all historical logs and render the history page
    logs = get_full_history()
    return render_template('history.html', logs=logs)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)