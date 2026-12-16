"""
STEP 1 - EXPERIMENTS (things you can change and show live)
==========================================================
Same program as step1_webcam.py, with experiments ready to try.

HOW TO USE:
  1. Run:  python live.py step1_webcam_experiments.py
  2. Remove the  #  in front of ONE experiment line
  3. Press Cmd + S  ->  the window restarts with your change
  4. Put the  #  back before trying the next one

  Places marked  <-- CHANGE  are values you can edit directly.
  Lines marked   [A1], [B2] ...  are extra lines you can switch on.

  Rule: try ONE experiment at a time (some of them don't work together).
"""
import cv2

# ============ PART A: SETUP (runs once) ============

cap = cv2.VideoCapture(0)          # <-- CHANGE: 0 = built-in camera, 1 = second camera
if not cap.isOpened():
    raise SystemExit("Could not open the webcam.")

# [A1] Ask the camera for a smaller picture (runs faster):
# cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640); cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)


# ============ PART B: THE LOOP (runs ~30 times every second) ============

while True:
    ok, frame = cap.read()         # take ONE photo from the camera
    if not ok:
        break

    frame = cv2.flip(frame, 1)     # <-- CHANGE: 1 = mirror, 0 = upside down, -1 = both
                                   #     (or put # in front to turn the mirror off)

    # ---------- B. "A PICTURE IS JUST NUMBERS" (output in the terminal) ----------
    # [B1] Size of the picture  -> (height, width, 3 colours):
    # print(frame.shape)

    # [B2] Colour of ONE pixel  -> [Blue Green Red], each 0 to 255:
    # print(frame[100, 100])

    # [B3] Colour of the pixel in the CENTRE of the screen:
    # print(frame[frame.shape[0] // 2, frame.shape[1] // 2])

    # ---------- C. FUN FILTERS (switch on ONE) ----------
    # [C1] Black & white:
    # frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # [C2] Blurry  (change 35 to any ODD number - bigger = blurrier):
    # frame = cv2.GaussianBlur(frame, (35, 35), 0)

    # [C3] Sketch / outline drawing  (change 100, 200 for more or fewer lines):
    # frame = cv2.Canny(frame, 100, 200)

    # [C4] Negative photo:
    # frame = 255 - frame

    # [C5] Brighter  (change 80: bigger = brighter, negative = darker):
    # frame = cv2.convertScaleAbs(frame, alpha=1, beta=80)

    # [C6] More contrast  (change 1.8: bigger = stronger):
    # frame = cv2.convertScaleAbs(frame, alpha=1.8, beta=0)

    # [C7] Blue faces! Swap Blue and Red  (shows OpenCV uses BGR, not RGB):
    # frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # [C8] Only RED colour  (switch off Blue = 0 and Green = 1):
    # frame[:, :, 0] = 0; frame[:, :, 1] = 0

    # [C9] Only GREEN colour:
    # frame[:, :, 0] = 0; frame[:, :, 2] = 0

    # [C10] Zoom in  (keep rows 150-550 and columns 300-900):
    # frame = frame[150:550, 300:900]

    # [C11] Pixel / retro game look  (change 64, 36: smaller = bigger pixels):
    # small = cv2.resize(frame, (64, 36)); frame = cv2.resize(small, (frame.shape[1], frame.shape[0]), interpolation=cv2.INTER_NEAREST)

    # [C12] Cartoon look  (smooth colours + dark outlines):
    # frame = cv2.bitwise_and(cv2.bilateralFilter(frame, 9, 150, 150), cv2.bilateralFilter(frame, 9, 150, 150), mask=255 - cv2.Canny(frame, 80, 160))

    # ---------- D. DRAW ON TOP (a preview of step 2) ----------
    # [D1] Text:
    # cv2.putText(frame, "Hello Class!", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)

    # [D2] A red dot in the top-left corner - this is where (0, 0) is:
    # cv2.circle(frame, (20, 20), 15, (0, 0, 255), -1)

    # [D3] Paint a block of pixels red by changing the numbers directly:
    # frame[100:200, 100:300] = (0, 0, 255)

    cv2.imshow("Step 1 - Webcam", frame)          # <-- CHANGE: the window title

    key = cv2.waitKey(1) & 0xFF                   # <-- CHANGE: waitKey(1) -> waitKey(500) = slow motion!
    if key == ord("q"):                           # <-- CHANGE: the quit key, e.g. ord("x")
        break

    # [E1] Press S to save a photo (selfie.png appears in the project folder):
    # if key == ord("s"): cv2.imwrite("selfie.png", frame); print("Saved selfie.png")

cap.release()
cv2.destroyAllWindows()
