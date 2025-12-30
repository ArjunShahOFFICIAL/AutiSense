from database import log_emotion
from datetime import datetime

import cv2
import mediapipe as mp

mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh()

def detect_emotion():
    cap = cv2.VideoCapture(0)

    emotion = "Neutral 😐"

    while True:
        ret, frame = cap.read()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = face_mesh.process(rgb)

        if result.multi_face_landmarks:
            emotion = "Happy 😊"   # demo logic
            cv2.putText(frame, emotion, (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        cv2.imshow("AUTISENSE - Emotion Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return emotion

import pyttsx3

engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

import speech_recognition as sr

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        audio = r.listen(source)
    try:
        return r.recognize_google(audio)
    except:
        return "Could not understand"
    
from datetime import datetime
import time

tasks = []

def add_task(task, task_time):
    tasks.append((task, task_time))

def check_tasks():
    now = datetime.now().strftime("%H:%M")
    for task, time_ in tasks:
        if time_ == now:
            return task
    return None

import sqlite3

conn = sqlite3.connect("autisense.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS emotions (
    id INTEGER PRIMARY KEY,
    emotion TEXT,
    time TEXT
)
""")

def log_emotion(emotion, time):
    cursor.execute("INSERT INTO emotions VALUES (NULL, ?, ?)", (emotion, time))
    conn.commit()

def get_logs():
    return cursor.execute("SELECT * FROM emotions").fetchall()

from flask import Flask, render_template
from database import get_logs

app = Flask(__name__)

@app.route("/")
def dashboard():
    logs = get_logs()
    return render_template("dashboard.html", logs=logs)

app.run(debug=True)

last_logged_time = None
current_time = datetime.now()

if last_logged_time is None or (current_time - last_logged_time).seconds > 5:
    log_emotion(emotion, current_time.strftime("%H:%M:%S"))
    last_logged_time = current_time