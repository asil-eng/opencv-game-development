"""
STEP 3 - Track your FACE (our first "controller")
=================================================
No object needed - the computer finds your face and follows it.

How it works:
  1. OpenCV comes with a ready-made face detector (a "Haar cascade").
     It was trained on thousands of face photos to spot the pattern of a face:
     dark eyes, lighter cheeks, a bright nose bridge...
  2. We give it a black & white, smaller copy of the frame (faster!).
  3. It returns a box (x, y, width, height) for every face it finds.
  4. The CENTRE of the biggest box = our player position.

Run:   python step3_face_tracker.py        (press Q to quit)
"""
import cv2

# Load OpenCV's built-in face detector (the file comes with OpenCV)
face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

SCALE = 4      # detect on a 4x smaller image -> much faster

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam.")

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    # 1. Make a small black & white copy (the detector doesn't need colour)
    small = cv2.resize(frame, (w // SCALE, h // SCALE))
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    # 2. Find faces -> list of boxes (x, y, width, height)
    faces = face_detector.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(30, 30))

    # 3. Draw every face we found
    for (x, y, fw, fh) in faces:
        x, y, fw, fh = x * SCALE, y * SCALE, fw * SCALE, fh * SCALE   # back to full size
        cx, cy = x + fw // 2, y + fh // 2                              # centre of the face

        cv2.rectangle(frame, (x, y), (x + fw, y + fh), (0, 255, 0), 3)
        cv2.circle(frame, (cx, cy), 8, (0, 0, 255), -1)
        cv2.putText(frame, f"({cx}, {cy})", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    cv2.putText(frame, f"Faces found: {len(faces)}", (15, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    cv2.imshow("Step 3 - Face tracker", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
