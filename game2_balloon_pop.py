"""
GAME 2 - Balloon Pop  (hand-tracking controller)
================================================
Balloons float up from the bottom. Pop them with your INDEX FINGERTIP.
Don't touch the black bombs (-5 points)! You have 30 seconds. Two hands work.

New ideas compared with Game 1:
  * The controller is an AI hand tracker (no coloured object)
  * Circle-vs-point collision using distance (Pythagoras)
  * A countdown timer based on real time, not frames
  * A simple particle "pop" effect

Controls:   R = restart     Q = quit

Run:   python game2_balloon_pop.py
"""
import math
import random
import time

import cv2
from hand_tracker import HandTracker, INDEX_TIP

WINDOW = "Game 2 - Balloon Pop"
GAME_SECONDS = 30
COLORS = [(60, 60, 255), (60, 200, 60), (255, 140, 40), (200, 60, 220), (0, 215, 255)]


def new_balloon(w, h):
    bomb = random.random() < 0.15
    return {"x": random.randint(50, w - 50), "y": h + 50,
            "r": 35 if bomb else random.randint(30, 50),
            "speed": random.uniform(3, 6),
            "wobble": random.uniform(0, 6.28),
            "bomb": bomb,
            "color": (30, 30, 30) if bomb else random.choice(COLORS)}


def pop_effect(x, y, color):
    """Small particles flying out of the popped balloon."""
    return [{"x": x, "y": y, "vx": random.uniform(-9, 9), "vy": random.uniform(-9, 9),
             "life": 15, "color": color} for _ in range(14)]


def reset():
    return {"score": 0, "balloons": [], "particles": [], "start": time.time(),
            "last_spawn": 0.0, "over": False}


def text(img, msg, pos, scale=1.0, color=(255, 255, 255), thick=2):
    cv2.putText(img, msg, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thick + 3)
    cv2.putText(img, msg, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thick)


cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam.")
tracker = HandTracker(max_hands=2)
state = reset()

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]
    now = time.time()
    time_left = max(0, GAME_SECONDS - (now - state["start"]))

    # ---------------- INPUT ----------------
    hands = tracker.find_hands(frame)
    fingertips = [hand[INDEX_TIP] for hand in hands]

    # ---------------- UPDATE ----------------
    if not state["over"]:
        if time_left == 0:
            state["over"] = True

        if now - state["last_spawn"] > 0.6:                       # new balloon every 0.6 s
            state["balloons"].append(new_balloon(w, h))
            state["last_spawn"] = now

        for b in state["balloons"][:]:
            b["y"] -= b["speed"]
            b["wobble"] += 0.08
            bx = int(b["x"] + math.sin(b["wobble"]) * 15)        # sway side to side

            # Collision: is any fingertip inside the circle?
            if any(math.dist((fx, fy), (bx, b["y"])) < b["r"] for fx, fy in fingertips):
                state["score"] += -5 if b["bomb"] else 1
                state["particles"] += pop_effect(bx, int(b["y"]), b["color"])
                state["balloons"].remove(b)
            elif b["y"] < -b["r"]:                                # floated away
                state["balloons"].remove(b)

    for p in state["particles"][:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1
        if p["life"] <= 0:
            state["particles"].remove(p)

    # ---------------- DRAW ----------------
    for b in state["balloons"]:
        bx = int(b["x"] + math.sin(b["wobble"]) * 15)
        by = int(b["y"])
        cv2.line(frame, (bx, by + b["r"]), (bx, by + b["r"] + 40), (220, 220, 220), 1)  # string
        cv2.ellipse(frame, (bx, by), (b["r"], int(b["r"] * 1.2)), 0, 0, 360, b["color"], -1)
        cv2.circle(frame, (bx - b["r"] // 3, by - b["r"] // 3), b["r"] // 6, (255, 255, 255), -1)  # shine
        if b["bomb"]:
            text(frame, "X", (bx - 12, by + 12), 1.1, (0, 0, 255), 3)

    for p in state["particles"]:
        cv2.circle(frame, (int(p["x"]), int(p["y"])), 4, p["color"], -1)

    tracker.draw(frame, hands)
    for fx, fy in fingertips:
        cv2.circle(frame, (fx, fy), 14, (0, 255, 0), 3)          # the "needle"

    text(frame, f"Score: {state['score']}", (15, 40))
    text(frame, f"Time: {time_left:4.1f}", (w - 210, 40),
         color=(0, 0, 255) if time_left < 5 else (255, 255, 255))
    if not hands and not state["over"]:
        text(frame, "Show your hand!", (w // 2 - 130, 40), 1, (0, 255, 255))

    if state["over"]:
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.55, frame, 0.45, 0)
        text(frame, "TIME'S UP!", (w // 2 - 180, h // 2 - 20), 2, (0, 255, 255), 4)
        text(frame, f"Score: {state['score']}   -   press R", (w // 2 - 200, h // 2 + 40))

    cv2.imshow(WINDOW, frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    elif key == ord("r"):
        state = reset()

tracker.close()
cap.release()
cv2.destroyAllWindows()
