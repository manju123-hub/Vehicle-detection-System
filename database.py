import sqlite3
from datetime import datetime

DB_PATH = "vehicle_logs.db"

def setup_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicle_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plate_number TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            snapshot_path TEXT NOT NULL
        )
    ''')
    
    # Safely upgrade existing database with new columns
    try:
        cursor.execute("ALTER TABLE vehicle_entries ADD COLUMN gate_name TEXT DEFAULT 'Unknown'")
        cursor.execute("ALTER TABLE vehicle_entries ADD COLUMN session_id TEXT DEFAULT 'legacy'")
    except sqlite3.OperationalError:
        pass # Columns already exist, which is fine
        
    conn.commit()
    conn.close()

def can_log_vehicle(plate_number, session_id):
    # Now checks the 10-second rule per session
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT timestamp FROM vehicle_entries 
        WHERE plate_number = ? AND session_id = ?
        ORDER BY id DESC LIMIT 1
    ''', (plate_number, session_id))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        last_time_str = row[0]
        last_time = datetime.strptime(last_time_str, "%Y-%m-%d %H:%M:%S")
        time_diff = (datetime.now() - last_time).total_seconds()
        
        if time_diff < 10:
            return False
            
    return True

def log_vehicle(plate_number, snapshot_path, gate_name, session_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute('''
        INSERT INTO vehicle_entries (plate_number, timestamp, snapshot_path, gate_name, session_id)
        VALUES (?, ?, ?, ?, ?)
    ''', (plate_number, current_time, snapshot_path, gate_name, session_id))
    
    conn.commit()
    conn.close()
    print(f"[DB] Logged: {plate_number} at {gate_name}")

def get_logs_by_session(session_id):
    # Only fetch logs for the CURRENT active session
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT plate_number, timestamp, snapshot_path, gate_name 
        FROM vehicle_entries 
        WHERE session_id = ? 
        ORDER BY id DESC LIMIT 50
    ''', (session_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [{"plate": r[0], "time": r[1], "snapshot": r[2], "gate": r[3]} for r in rows]

def get_full_history():
    # Fetch all logs for the history page
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT plate_number, timestamp, snapshot_path, gate_name 
        FROM vehicle_entries 
        ORDER BY id DESC LIMIT 500
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [{"plate": r[0], "time": r[1], "snapshot": r[2], "gate": r[3]} for r in rows]    