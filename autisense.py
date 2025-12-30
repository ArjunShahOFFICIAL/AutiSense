import cv2
import mediapipe as mp
import pyttsx3
import threading
import queue
import time

from database import log_event
from datetime import datetime
# =====================================================
# TEXT-TO-SPEECH (HUMAN-LIKE, NON-BLOCKING)
# =====================================================
engine = pyttsx3.init()
engine.setProperty("rate", 135)      # slower, natural
engine.setProperty("volume", 0.9)

# Pick best macOS human voice
voices = engine.getProperty("voices")
for v in voices:
    if "Samantha" in v.name or "Alex" in v.name:
        engine.setProperty("voice", v.id)
        break

speech_queue = queue.Queue()
SPEECH_COOLDOWN = 6
last_spoken_time = 0

def speech_worker():
    while True:
        text = speech_queue.get()
        if text:
            engine.say(text)
            engine.runAndWait()
        speech_queue.task_done()

threading.Thread(target=speech_worker, daemon=True).start()

def speak(text):
    global last_spoken_time
    if time.time() - last_spoken_time > SPEECH_COOLDOWN:
        speech_queue.put(text)
        last_spoken_time = time.time()

# =====================================================
# MEDIAPIPE FACE SETUP
# =====================================================
mp_face = mp.solutions.face_mesh.FaceMesh(
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

# =====================================================
# EMOTION CLASSIFICATION (AUTISM-RELEVANT, STABLE)
# =====================================================
def classify_emotion(lm):
    mouth_open = abs(lm[13].y - lm[14].y)
    mouth_width = abs(lm[78].x - lm[308].x)
    eye_open = abs(lm[159].y - lm[145].y)
    brow_raise = abs(lm[70].y - lm[105].y)

    # ---- STRONG EXPRESSIONS FIRST ----
    if mouth_open > 0.055 and eye_open > 0.028:
        return "Engaged 😊"

    if brow_raise > 0.04 and eye_open > 0.025:
        return "Surprised 😮"

    if eye_open > 0.032:
        return "Anxious 😣"

    if mouth_width < 0.028 and eye_open < 0.018:
        return "Frustrated 😠"

    # ---- SOFT STATES ----
    if eye_open < 0.013:
        return "Withdrawn 😶"

    if mouth_open < 0.008:
        return "Bored 😑"

    if brow_raise > 0.025:
        return "Confused 😕"

    return "Neutral 😐"

# =====================================================
# COACHING RESPONSES (AUTISM-SAFE)
# =====================================================
RESPONSES = {
    "Confused 😕": "They look confused. Try explaining more simply.",
    "Bored 😑": "They may be losing interest. Changing your approach could help.",
    "Anxious 😣": "They seem anxious. Speaking calmly may help.",
    "Frustrated 😠": "They appear frustrated. A short pause might help.",
    "Withdrawn 😶": "They seem withdrawn. Giving space could help."
}

# =====================================================
# MAIN LOOP (SMOOTH VIDEO + STABLE EMOTIONS)
# =====================================================
cap = cv2.VideoCapture(0)
emotion_history = []
HISTORY_SIZE = 5

print("🧠 AUTISENSE – AI Social Mirror running")
print("Press Q to quit")

while True:
    ret, frame = cap.read()
    
    if not ret:
        break
    frame = cv2.flip(frame, 1)  # Mirror the camera
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = mp_face.process(rgb)

    if results.multi_face_landmarks:
        lm = results.multi_face_landmarks[0].landmark
        emotion = classify_emotion(lm)

        # Emotion smoothing
        emotion_history.append(emotion)
        if len(emotion_history) > HISTORY_SIZE:
            emotion_history.pop(0)

        stable_emotion = max(set(emotion_history), key=emotion_history.count)

        # Display emotion
        cv2.putText(
            frame,
            stable_emotion,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        # Speak only for meaningful emotions
        if stable_emotion in RESPONSES:
            speak(RESPONSES[stable_emotion])
            log_event(
            stable_emotion,
            RESPONSES[stable_emotion],
            datetime.now().strftime("%H:%M:%S")
        )
    cv2.imshow("AUTISENSE – AI Social Mirror", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

