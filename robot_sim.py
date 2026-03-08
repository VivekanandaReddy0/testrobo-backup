import requests
import sounddevice as sd
import soundfile as sf
import os
import cv2

SERVER_URL = "http://127.0.0.1:5000/ask"

# -----------------------------
# Emotions
# -----------------------------
faces = {
    "IDLE": "( o_o )",
    "LISTENING": "( O_O )",
    "THINKING": "( -_- )",
    "TALKING": "( ^_^ )",
    "MOVING": "( >_< )",
}

def show_emotion(state):
    print("\nRobot Face:", faces.get(state, "( o_o )"))

# -----------------------------
# Motors
# -----------------------------
def motor_action(cmd):
    print("[MOTOR]:", cmd)

# -----------------------------
# Camera
# -----------------------------
def capture_camera():
    print("[CAMERA] Capturing...")
    cam = cv2.VideoCapture(0)
    if cam.isOpened():
        ret, frame = cam.read()
        if ret:
            cv2.imwrite("camera.jpg", frame)
            print("[CAMERA] Saved camera.jpg")
    cam.release()

# -----------------------------
# Audio
# -----------------------------
def play_audio(filename):
    if not os.path.exists(filename):
        return
    try:
        data, fs = sf.read(filename, dtype='float32')
        sd.play(data, fs)
        sd.wait()
    except Exception as e:
        print("[AUDIO ERROR]", e)

# -----------------------------
# AI Call
# -----------------------------
def ask_ai(text):
    show_emotion("THINKING")
    try:
        r = requests.post(SERVER_URL, json={"text": text}, timeout=60)
        data = r.json()
        return data.get("command", "NONE")
    except Exception as e:
        print("[AI ERROR]", e)
        return "NONE"

# -----------------------------
# Main Loop
# -----------------------------
print("=== AI Robot Simulator Started ===")
show_emotion("IDLE")

while True:
    user = input("\nYou: ")

    show_emotion("LISTENING")

    command = ask_ai(user)

    show_emotion("TALKING")
    play_audio("reply.wav")

    if command != "NONE":
        show_emotion("MOVING")
        if command == "CAMERA":
            capture_camera()
        else:
            motor_action(command)

    show_emotion("IDLE")

