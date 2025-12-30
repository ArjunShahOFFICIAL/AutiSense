import cv2
import mediapipe as mp
from flask import Flask, render_template
from database import log_emotion, get_logs, get_emotion_summary
from datetime import datetime
import threading
import pyttsx3
import time

# -------------------- FLASK APP --------------------
app = Flask(__name__)

@app.route("/")
def dashboard():
    logs = get_logs()
    summary = get_emotion_summary()
    return render_template("dashboard.html", logs=logs, summary=summary)

def run_flask():
    app.run(debug=False, use_reloader=False)

# -------------------- SPEECH ENGINE --------------------
engine = pyttsx3.init()
engine.setProperty('rate', 155)
engine.setProperty('volume', 1.0)

voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

def speak(text):
    engine.say(text)
    engine.runAndWait()

def respond_to_emotion(emotion):
    responses = {
        "Happy 😊": "You look happy. That’s good. Keep going.",
        "Sad 😢": "I see you are feeling sad. It’s okay. Let’s take a slow breath together.",
        "Anxious 😣": "This feels overwhelming. Let’s slow down. You are safe right now.",
        "Frustrated 😠": "I know this is frustrating. You can take a short break.",
        "Withdrawn 😶": "It’s okay to be quiet. I’m here with you."
    }
    if emotion in responses:
        speak(responses[emotion])

# -------------------- MEDIAPIPE FACE --------------------
mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)

last_logged_time = None
last_spoken_time = None

# -------------------- EMOTION CLASSIFICATION --------------------
def classify_emotion(landmarks):
    mouth_open = abs(landmarks[13].y - landmarks[14].y)
    mouth_width = abs(landmarks[78].x - landmarks[308].x)
    eye_open = abs(landmarks[159].y - landmarks[145].y)
    eyebrow_raise = abs(landmarks[70].y - landmarks[105].y)

    if mouth_open > 0.05 and mouth_width > 0.04:
        return "Happy 😊"
    elif eye_open > 0.028 and eyebrow_raise > 0.03:
        return "Anxious 😣"
    elif mouth_open < 0.01 and eye_open < 0.012:
        return "Withdrawn 😶"
    elif mouth_width < 0.03 and eye_open < 0.02:
        return "Frustrated 😠"
    elif eye_open < 0.015:
        return "Sad 😢"
    else:
        return "Neutral 😐"

# -------------------- CAMERA LOOP --------------------
def run_camera():
    global last_logged_time, last_spoken_time

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]
            landmarks = face_landmarks.landmark

            emotion = classify_emotion(landmarks)

            # Draw face mesh (visual proof for judges)
            for lm in landmarks:
                h, w, _ = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                cv2.circle(frame, (cx, cy), 1, (0, 255, 0), -1)

            cv2.putText(frame, emotion, (30, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            now = datetime.now()

            # Log emotion every 5 seconds
            if last_logged_time is None or (now - last_logged_time).seconds >= 5:
                log_emotion(emotion, now.strftime("%H:%M:%S"))
                last_logged_time = now

            # Speak only for specific emotions, every 10 seconds
            if emotion in ["Happy 😊", "Sad 😢", "Anxious 😣", "Frustrated 😠", "Withdrawn 😶"]:
                if last_spoken_time is None or (now - last_spoken_time).seconds >= 10:
                    respond_to_emotion(emotion)
                    last_spoken_time = now

        cv2.imshow("AUTISENSE – Emotion & Face Recognition", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# -------------------- START SYSTEM --------------------
if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    run_camera()