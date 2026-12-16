"""
STEP 2 - Drawing on the frame (our game "screen")
=================================================
Shapes + text + a ball that moves and bounces = the first animation.

Teach:
  * Coordinates: (0, 0) is the TOP-LEFT. x grows right, y grows DOWN.
  * Colours are (Blue, Green, Red), not RGB!
  * Position += velocity every frame  ->  movement.
  * Flip the velocity at the edges     ->  bouncing.

Run:   python step2_drawing.py        (press Q to quit)
"""
import time
import cv2

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam.")

ball_x, ball_y = 100, 100      # position
vel_x, vel_y = 20, 15            # speed in pixels per frame
radius = 10
prev_time = time.time()

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    # ---------- UPDATE ----------
    ball_x += vel_x
    ball_y += vel_y
    if ball_x - radius < 0 or ball_x + radius > w:
        vel_x = -vel_x
    if ball_y - radius < 0 or ball_y + radius > h:
        vel_y = -vel_y

    # ---------- DRAW ----------
    cv2.rectangle(frame, (20, 20), (300, 90), (50, 50, 50), -1)           # filled box (-1)
    cv2.putText(frame, "Hello OpenCV!", (35, 68),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 2)
    cv2.line(frame, (0, h - 40), (w, h - 40), (0, 255, 255), 3)            # yellow line
    cv2.circle(frame, (ball_x, ball_y), radius, (0, 0, 255), -1)           # red ball
    cv2.circle(frame, (ball_x, ball_y), radius, (255, 255, 255), 2)        # white outline

    # FPS counter - how fast is our game loop?
    now = time.time()
    fps = 1 / max(now - prev_time, 1e-6)
    prev_time = now
    cv2.putText(frame, f"FPS: {fps:.0f}", (w - 160, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Step 2 - Drawing", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
