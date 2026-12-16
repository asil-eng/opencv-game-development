"""
STEP 3 - Track a coloured object (our first "controller")
=========================================================
Hold up something brightly coloured (a ball, a cap, a sticky note).

How it works:
  1. Convert BGR -> HSV. In HSV, "which colour" (Hue) is separate from
     brightness, so tracking survives lighting changes much better.
  2. cv2.inRange keeps only pixels inside our HSV range -> black/white "mask".
  3. Find the biggest white blob (contour) -> its centre is our player position.

Controls:
  C  = calibrate: hold the object inside the centre box and press C
  Q  = quit
  The sliders in the "Mask" window let you fine-tune the range by hand.

Run:   python step3_color_tracker.py
"""
import cv2
import numpy as np


def nothing(_):
    pass


# Two windows, placed SIDE BY SIDE (otherwise they open on top of each other)
cv2.namedWindow("Step 3 - Colour tracker", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Step 3 - Colour tracker", 720, 405)
cv2.moveWindow("Step 3 - Colour tracker", 0, 40)
cv2.namedWindow("Mask", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Mask", 640, 360)
cv2.moveWindow("Mask", 730, 40)

# Default range = a blue-ish object. Press C to calibrate to YOUR object.
for name, val, mx in [("H low", 95, 179), ("H high", 130, 179),
                      ("S low", 100, 255), ("S high", 255, 255),
                      ("V low", 60, 255), ("V high", 255, 255)]:
    cv2.createTrackbar(name, "Mask", val, mx, nothing)


def calibrate(hsv):
    """Sample the centre of the frame and set the sliders around that colour."""
    h, w = hsv.shape[:2]
    patch = hsv[h // 2 - 15:h // 2 + 15, w // 2 - 15:w // 2 + 15].reshape(-1, 3)
    hue, sat, val = np.median(patch, axis=0).astype(int)
    cv2.setTrackbarPos("H low", "Mask", max(hue - 10, 0))
    cv2.setTrackbarPos("H high", "Mask", min(hue + 10, 179))
    cv2.setTrackbarPos("S low", "Mask", max(sat - 70, 40))
    cv2.setTrackbarPos("S high", "Mask", 255)
    cv2.setTrackbarPos("V low", "Mask", max(val - 70, 40))
    cv2.setTrackbarPos("V high", "Mask", 255)
    print(f"Calibrated to HSV = ({hue}, {sat}, {val})")


cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam.")

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower = np.array([cv2.getTrackbarPos(n, "Mask") for n in ("H low", "S low", "V low")])
    upper = np.array([cv2.getTrackbarPos(n, "Mask") for n in ("H high", "S high", "V high")])

    mask = cv2.inRange(hsv, lower, upper)
    mask = cv2.erode(mask, None, iterations=2)      # remove small noise dots
    mask = cv2.dilate(mask, None, iterations=2)     # fill the object back in

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        biggest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(biggest) > 500:
            (x, y), r = cv2.minEnclosingCircle(biggest)
            cv2.circle(frame, (int(x), int(y)), int(r), (0, 255, 0), 3)
            cv2.circle(frame, (int(x), int(y)), 6, (0, 0, 255), -1)
            cv2.putText(frame, f"({int(x)}, {int(y)})", (int(x) + 10, int(y) - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    # Calibration box in the centre
    cv2.rectangle(frame, (w // 2 - 15, h // 2 - 15), (w // 2 + 15, h // 2 + 15), (255, 255, 255), 2)
    cv2.putText(frame, "Put object in box, press C", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    cv2.imshow("Step 3 - Colour tracker", frame)
    cv2.imshow("Mask", mask)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord("c"):
        calibrate(hsv)

cap.release()
cv2.destroyAllWindows()
