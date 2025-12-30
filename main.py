from emotion_detector import detect_emotion
from speech_assist import speak
from scheduler import add_task, check_tasks
from database import log_emotion
from datetime import datetime
import threading
import dashboard

# Add sample task
add_task("Therapy Session", "17:00")

emotion = detect_emotion()

log_emotion(emotion, datetime.now().strftime("%H:%M"))

if "Sad" in emotion:
    speak("I see you are feeling sad. Take a deep breath.")

task = check_tasks()
if task:
    speak(f"It is time for {task}")

# Run dashboard
threading.Thread(target=dashboard.app.run).start()