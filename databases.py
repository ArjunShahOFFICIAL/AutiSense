import sqlite3

conn = sqlite3.connect("autisense.db", check_same_thread=False)
cursor = conn.cursor()

# Create table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS emotion_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emotion TEXT,
    advice TEXT,
    time TEXT
)
""")

# ✅ THIS FUNCTION WAS MISSING
def log_event(emotion, advice, time):
    cursor.execute(
        "INSERT INTO emotion_logs (emotion, advice, time) VALUES (?, ?, ?)",
        (emotion, advice, time)
    )
    conn.commit()

def get_logs():
    cursor.execute(
        "SELECT emotion, advice, time FROM emotion_logs ORDER BY id DESC"
    )
    return cursor.fetchall()

def get_summary():
    cursor.execute("""
        SELECT emotion, COUNT(*) 
        FROM emotion_logs 
        GROUP BY emotion
    """)
    return cursor.fetchall()