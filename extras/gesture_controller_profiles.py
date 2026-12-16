"""
GESTURE CONTROLLER - play ANY keyboard game with your hand
==========================================================
Your hand gestures press real keyboard keys, so you can control games in
the browser or any app: Chrome Dino, Subway Surfers, racing games...

How it works:
  1. OpenCV reads the webcam
  2. MediaPipe finds your hand (hand_tracker.py)
  3. We decide which GESTURE you're making (open palm, fist, hand on the left...)
  4. pynput presses the KEY linked to that gesture
  5. Whatever window is active (your game!) receives the key

Run:
    python gesture_controller.py dino      # Chrome Dino     (pinch = jump, fist = duck)
    python gesture_controller.py subway    # Subway Surfers  (quick SWIPE left/right/up/down)
    python gesture_controller.py racing    # racing games    (palm = gas, fist = brake, left/right = steer)

Then CLICK ON YOUR GAME WINDOW during the 5-second countdown.
Stop: click the webcam window and press Q (or Ctrl+C in the terminal).

Mac: the first time, allow "Accessibility" for Terminal / VS Code in
System Settings > Privacy & Security > Accessibility, or no keys will be pressed.
"""
import math
import sys
import time
from collections import deque

import cv2
from pynput.keyboard import Controller, Key

from hand_tracker import HandTracker

# =====================================================================
# PROFILES: which gesture presses which key, for each game.
#   "tap"  = press once when the gesture starts   (jump, change lane)
#   "hold" = keep the key down while you hold it  (accelerate, steer, duck)
# Make your own profile for any game by copying one below!
# =====================================================================
PROFILES = {
    "dino": {
        "pinch":     ("space", "tap"),     # jump  (touch thumb + index finger)
        "fist":      ("down",  "hold"),    # duck
    },
    "subway": {
        "swipe_left":  ("left",  "tap"),   # quick flick LEFT  -> change lane left
        "swipe_right": ("right", "tap"),   # quick flick RIGHT -> change lane right
        "swipe_up":    ("up",    "tap"),   # quick flick UP    -> jump
        "swipe_down":  ("down",  "tap"),   # quick flick DOWN  -> roll
    },
    "racing": {
        "open_palm":  ("up",    "hold"),   # gas
        "fist":       ("down",  "hold"),   # brake / reverse
        "zone_left":  ("left",  "hold"),   # steer left
        "zone_right": ("right", "hold"),   # steer right
    },
}

STABLE_FRAMES = 2        # a gesture must be seen this many frames in a row (stops flicker)
COUNTDOWN = 5            # seconds to click on your game window
PREVIEW_W = 480          # size of the small webcam window

KEY_NAMES = {"space": Key.space, "up": Key.up, "down": Key.down, "left": Key.left,
             "right": Key.right, "enter": Key.enter, "shift": Key.shift}


def to_key(name):
    return KEY_NAMES.get(name, name)        # single letters like "w" are used as-is


def finger_extended(hand, tip, pip):
    """A finger is straight if its TIP is further from the wrist than its middle joint.
    Using distance (not 'higher on screen') works even when the hand is tilted."""
    return math.dist(hand[tip], hand[0]) > math.dist(hand[pip], hand[0]) * 1.1


def is_pinch(hand):
    """Thumb tip (4) touching index tip (8)?  Compared with hand size, so it works
    whether your hand is near or far from the camera."""
    hand_size = math.dist(hand[0], hand[9])          # wrist -> middle of palm
    return math.dist(hand[4], hand[8]) < hand_size * 0.35


def hand_shape(hand):
    """Name the shape of the hand."""
    if is_pinch(hand):
        return "pinch"
    up = [finger_extended(hand, tip, pip) for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]]
    if sum(up) >= 4:
        return "open_palm"
    if sum(up) == 0:
        return "fist"
    if up == [True, False, False, False]:
        return "point"
    if up == [True, True, False, False]:
        return "peace"
    return None


def hand_zones(hand, w, h):
    """Which part of the screen is the palm in? (left / right / up / down)"""
    x, y = hand[9]                           # 9 = middle of the palm
    zones = set()
    if x < w * 0.33:
        zones.add("zone_left")
    elif x > w * 0.67:
        zones.add("zone_right")
    if y < h * 0.33:
        zones.add("zone_up")
    elif y > h * 0.70:
        zones.add("zone_down")
    return zones


# ---------------- SWIPES ----------------
SWIPE_DISTANCE = 0.10    # hand must travel 10% of the screen width...
SWIPE_TIME = 0.20        # ...within 0.2 seconds  -> slow moves are ignored
SWIPE_COOLDOWN = 0.30    # wait this long before the next swipe can fire
OPPOSITE_BLOCK = 0.60    # ignore the opposite direction for this long (your hand moving back)
OPPOSITE = {"left": "right", "right": "left", "up": "down", "down": "up"}


class SwipeDetector:
    """Spots a FAST flick of the palm in one direction, wherever the hand is."""

    def __init__(self):
        self.history = deque()         # recent (time, x, y) of the palm
        self.ready_at = 0.0
        self.last_dir = None
        self.last_time = 0.0

    def reset(self):
        self.history.clear()

    def update(self, palm, w, h, now):
        x, y = palm[0] / w, palm[1] / w          # both divided by width -> same scale
        self.history.append((now, x, y))
        while now - self.history[0][0] > SWIPE_TIME:
            self.history.popleft()
        if now < self.ready_at:
            return None

        _, x0, y0 = self.history[0]
        dx, dy = x - x0, y - y0                  # how far the palm moved recently
        direction = None
        if abs(dx) > SWIPE_DISTANCE and abs(dx) > abs(dy) * 1.3:
            direction = "right" if dx > 0 else "left"
        elif abs(dy) > SWIPE_DISTANCE and abs(dy) > abs(dx) * 1.3:
            direction = "down" if dy > 0 else "up"   # y grows DOWN the screen
        if direction is None:
            return None

        self.history.clear()
        self.ready_at = now + SWIPE_COOLDOWN
        if direction == OPPOSITE.get(self.last_dir) and now - self.last_time < OPPOSITE_BLOCK:
            return None                          # that was just your hand coming back
        self.last_dir, self.last_time = direction, now
        return "swipe_" + direction


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "dino"
    if name not in PROFILES:
        raise SystemExit(f"Unknown profile '{name}'. Choose one of: {', '.join(PROFILES)}")
    profile = PROFILES[name]
    uses_zones = any(g.startswith("zone_") for g in profile)
    swipes = SwipeDetector()
    steady = {g: v for g, v in profile.items() if not g.startswith("swipe_")}   # pose gestures

    keyboard = Controller()
    tracker = HandTracker(max_hands=1)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise SystemExit("Could not open the webcam.")

    window = f"Gesture Controller - {name}"
    cv2.namedWindow(window)
    try:
        cv2.setWindowProperty(window, cv2.WND_PROP_TOPMOST, 1)   # keep the preview on top
    except cv2.error:
        pass

    seen = {g: 0 for g in steady}           # frames in a row each gesture was seen
    missing = {g: 0 for g in steady}        # frames in a row each gesture was NOT seen
    active = set()                          # gestures currently "on"
    start = time.time()
    last_action = ""

    print(f"Profile '{name}': " + ", ".join(f"{g} -> {k} ({m})" for g, (k, m) in profile.items()))
    print(f"Click on your game window within {COUNTDOWN} seconds!")

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            # ---------- 1. Find the hand and name the gestures ----------
            hands = tracker.find_hands(frame)
            current = set()
            swipe = None
            if not hands:
                swipes.reset()
            else:
                hand = hands[0]
                shape = hand_shape(hand)
                if shape:
                    current.add(shape)
                current |= hand_zones(hand, w, h)
                swipe = swipes.update(hand[9], w, h, time.time())
                tracker.draw(frame, [hand])
                cv2.circle(frame, hand[9], 12, (0, 255, 0), -1)

            counting_down = time.time() - start < COUNTDOWN

            # ---------- 2. Turn gestures into key presses ----------
            if swipe in profile and not counting_down:                     # swipes fire at once
                key_name = profile[swipe][0]
                keyboard.press(to_key(key_name))
                keyboard.release(to_key(key_name))
                last_action = f"{swipe} -> {key_name.upper()}"
                print(last_action)

            for g, (key_name, mode) in steady.items():
                if g in current:
                    seen[g] += 1
                    missing[g] = 0
                else:
                    missing[g] += 1
                    seen[g] = 0

                if counting_down:
                    continue

                if g not in active and seen[g] >= STABLE_FRAMES:          # gesture STARTED
                    active.add(g)
                    if mode == "tap":
                        keyboard.press(to_key(key_name))
                        keyboard.release(to_key(key_name))
                    else:
                        keyboard.press(to_key(key_name))
                    last_action = f"{g} -> {key_name.upper()}"
                    print(last_action)
                elif g in active and missing[g] >= STABLE_FRAMES:         # gesture ENDED
                    active.discard(g)
                    if mode == "hold":
                        keyboard.release(to_key(key_name))

            # ---------- 3. Draw the preview ----------
            if uses_zones:
                for x in (int(w * 0.33), int(w * 0.67)):
                    cv2.line(frame, (x, 0), (x, h), (255, 255, 0), 2)
                for y in (int(h * 0.33), int(h * 0.70)):
                    cv2.line(frame, (0, y), (w, y), (255, 255, 0), 2)

            if counting_down:
                left = COUNTDOWN - int(time.time() - start)
                msg, color = f"Click your game! {left}", (0, 255, 255)
            elif not hands:
                msg, color = "Show your hand", (0, 0, 255)
            else:
                held = [profile[g][0].upper() for g in active if profile[g][1] == "hold"]
                msg, color = ("HOLD: " + " + ".join(held)) if held else last_action, (0, 255, 0)

            small = cv2.resize(frame, (PREVIEW_W, int(h * PREVIEW_W / w)))
            cv2.putText(small, msg, (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 5)
            cv2.putText(small, msg, (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
            cv2.imshow(window, small)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except KeyboardInterrupt:
        pass
    finally:
        for g in active:                       # never leave a key stuck down!
            if profile[g][1] == "hold":
                keyboard.release(to_key(profile[g][0]))
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
