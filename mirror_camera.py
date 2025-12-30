import cv2

cap = cv2.VideoCapture(0)

print("Mirror camera running. Press Q to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 🔁 Mirror the frame (horizontal flip)
    mirror_frame = cv2.flip(frame, 1)

    cv2.imshow("Mirror Camera", mirror_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()