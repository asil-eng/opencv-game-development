"""
STEP 1 - Open the webcam
========================
The smallest possible OpenCV program: read frames from the camera and show them.

Key idea: this `while True` loop IS a game loop.
    read input  ->  (update)  ->  draw  ->  repeat ~30 times per second

Run:   python step1_webcam.py        (press Q to quit)
"""
import cv2

cap = cv2.VideoCapture(0)          # 0 = default webcam (try 1 if you have two)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam. On a Mac, allow camera access "
                     "for Terminal / VS Code in System Settings > Privacy.")

while True:
    ok, frame = cap.read()         # frame is a NumPy array: height x width x 3 (B, G, R)
    if not ok:
        break

    frame = cv2.flip(frame, 1) 
        # mirror it, so moving right feels like right
    
    print(frame.shape)

    cv2.imshow("Step 1 - Webcam", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):   # waitKey also lets the window refresh
        break

cap.release()
cv2.destroyAllWindows()
