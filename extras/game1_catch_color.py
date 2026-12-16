"""
GAME 1 - Catch the Falling Balls  (colour-tracking controller)
==============================================================
Move a coloured object left/right; the paddle follows it. Catch the falling
balls. Miss 3 and it's game over. Gold balls are worth 3 points.

Everything from steps 1-3, plus game logic:
  * lists of objects that spawn, move and get removed
  * collision detection
  * score, lives, difficulty that increases, game-over + restart

Controls:
  C = calibrate colour (hold object in the centre box first)
  M = toggle mouse control (backup if the room lighting is bad!)
  R = restart      Q = quit

Run:   python game1_catch.py
"""
import random
import cv2
import numpy as np

WINDOW = "Game 1 - Catch!"
PADDLE_W, PADDLE_H = 160, 25
BALL_R = 22

# Default HSV range (blue-ish). Press C to calibrate to your own object.
lower = np.array([95, 100, 60])
upper = np.array([130, 255, 255])

mouse_mode = False
mouse_x = 0


def on_mouse(event, x, y, flags, param):
    global mouse_x
    mouse_x = x


def find_object_x(frame):
    """Return the x position of the biggest blob of our colour, or None."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, lower, upper)
    mask = cv2.dilate(cv2.erode(mask, None, iterations=2), None, iterations=2)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    biggest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(biggest) < 500:
        return None
    x, y, bw, bh = cv2.boundingRect(biggest)
    cv2.rectangle(frame, (x, y), (x + bw, y + bh), (0, 255, 0), 2)   # show what we track
    return x + bw // 2


def calibrate(frame):
    global lower, upper
    h, w = frame.shape[:2]
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    patch = hsv[h // 2 - 15:h // 2 + 15, w // 2 - 15:w // 2 + 15].reshape(-1, 3)
    hue, sat, val = np.median(patch, axis=0).astype(int)
    lower = np.array([max(hue - 10, 0), max(sat - 70, 40), max(val - 70, 40)])
    upper = np.array([min(hue + 10, 179), 255, 255])
    print("Calibrated:", lower, upper)


def new_ball(w):
    gold = random.random() < 0.15
    return {"x": random.randint(BALL_R, w - BALL_R), "y": -BALL_R,
            "gold": gold}


def reset():
    return {"score": 0, "lives": 3, "balls": [], "frame_no": 0,
            "speed": 6.0, "over": False, "paddle_x": None}


def text(img, msg, pos, scale=1.0, color=(255, 255, 255), thick=2):
    cv2.putText(img, msg, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thick + 3)  # outline
    cv2.putText(img, msg, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thick)


cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam.")
cv2.namedWindow(WINDOW)
cv2.setMouseCallback(WINDOW, on_mouse)
state = reset()

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    clean = frame.copy()                 # untouched camera image (used for calibration)
    h, w = frame.shape[:2]
    paddle_y = h - 60
    if state["paddle_x"] is None:
        state["paddle_x"] = w // 2

    # ---------------- INPUT ----------------
    target_x = mouse_x if mouse_mode else find_object_x(frame)
    if target_x is not None:
        # smoothing: move 40% of the way to the target -> less jitter
        state["paddle_x"] += (target_x - state["paddle_x"]) * 0.4
    px = int(state["paddle_x"])

    # ---------------- UPDATE ----------------
    if not state["over"]:
        state["frame_no"] += 1
        spawn_every = max(15, 45 - state["score"])          # spawn faster as you score
        if state["frame_no"] % spawn_every == 0:
            state["balls"].append(new_ball(w))
        state["speed"] = 6 + state["score"] * 0.15             # fall faster as you score

        for ball in state["balls"][:]:                         # [:] = loop over a copy
            ball["y"] += state["speed"]

            # Collision: ball's bottom touches the paddle, and it's within paddle width
            hit_y = paddle_y - BALL_R <= ball["y"] <= paddle_y + PADDLE_H
            hit_x = abs(ball["x"] - px) <= PADDLE_W // 2 + BALL_R // 2
            if hit_y and hit_x:
                state["score"] += 3 if ball["gold"] else 1
                state["balls"].remove(ball)
            elif ball["y"] - BALL_R > h:                       # fell off the screen
                state["balls"].remove(ball)
                state["lives"] -= 1
                if state["lives"] <= 0:
                    state["over"] = True

    # ---------------- DRAW ----------------
    for ball in state["balls"]:
        color = (0, 215, 255) if ball["gold"] else (60, 60, 255)
        cv2.circle(frame, (ball["x"], int(ball["y"])), BALL_R, color, -1)
        cv2.circle(frame, (ball["x"], int(ball["y"])), BALL_R, (255, 255, 255), 2)

    cv2.rectangle(frame, (px - PADDLE_W // 2, paddle_y),
                  (px + PADDLE_W // 2, paddle_y + PADDLE_H), (255, 200, 0), -1)

    text(frame, f"Score: {state['score']}", (15, 40))
    text(frame, "Lives: " + "O " * state["lives"], (15, 80), color=(80, 80, 255))
    text(frame, "MOUSE" if mouse_mode else "COLOUR", (w - 150, 40), 0.8, (0, 255, 255))

    if not mouse_mode and state["frame_no"] < 90:              # hint at the start
        cv2.rectangle(frame, (w // 2 - 15, h // 2 - 15), (w // 2 + 15, h // 2 + 15), (255, 255, 255), 2)
        text(frame, "Object in box + press C", (w // 2 - 190, h // 2 - 30), 0.8)

    if state["over"]:
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.55, frame, 0.45, 0)  # dark transparent layer
        text(frame, "GAME OVER", (w // 2 - 170, h // 2 - 20), 2, (0, 0, 255), 4)
        text(frame, f"Score: {state['score']}   -   press R", (w // 2 - 200, h // 2 + 40))

    cv2.imshow(WINDOW, frame)

    # ---------------- KEYS ----------------
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    elif key == ord("c"):
        calibrate(clean)
    elif key == ord("m"):
        mouse_mode = not mouse_mode
    elif key == ord("r"):
        state = reset()

cap.release()
cv2.destroyAllWindows()
