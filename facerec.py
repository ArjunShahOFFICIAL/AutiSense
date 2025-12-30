import cv2
import mediapipe as mp
from flask import Flask, render_template
from database import log_emotion, get_logs
from datetime import datetime
import pyttsx3

app = Flask(__name__)

mp_face = mp.solutions.face_mesh.FaceMesh()
cap = cv2.VideoCapture(0)

last_logged_time = None

@app.route("/")
def dashboard():
    logs = get_logs()
    return render_template("dashboard.html", logs=logs)
def classify_emotion(landmarks):
    # Simple heuristic-based emotion detection
    mouth_open = abs(landmarks[13].y - landmarks[14].y)
    eye_open = abs(landmarks[159].y - landmarks[145].y)

    if mouth_open > 0.04:
        return "Happy 😊"
    elif eye_open < 0.015:
        return "Sad 😢"
    else:
        return "Neutral 😐"
def start_camera():
    global last_logged_time

    while True:
        ret, frame = cap.read()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = mp_face.process(rgb)

        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0].landmark
            emotion = classify_emotion(landmarks)

            cv2.putText(frame, emotion, (50,50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

            now = datetime.now()
            if last_logged_time is None or (now - last_logged_time).seconds > 5:
                log_emotion(emotion, now.strftime("%H:%M:%S"))
                last_logged_time = now

        cv2.imshow("AUTISENSE - Emotion Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        if emotion == "Sad 😢":
         speak("I see you are feeling sad. Take a deep breath. You are safe.")
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    import threading
    threading.Thread(target=start_camera).start()
    app.run(debug=True)

engine = pyttsx3.init()
def speak(text):
    engine.say(text)
    engine.runAndWait()
    
from database import get_logs, get_emotion_summary

@app.route("/")
def dashboard():
    logs = get_logs()
    summary = get_emotion_summary()
    return render_template("dashboard.html", logs=logs, summary=summary)