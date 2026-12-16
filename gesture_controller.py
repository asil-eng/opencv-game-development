"""
GESTURE CONTROLLER - your hand is a JOYSTICK for any keyboard game
==================================================================
Works with any game that uses the ARROW KEYS (+ SPACE):
Chrome Dino, Subway Surfers, racing games, Tetris, Pac-Man, Snake...

How to play:
  1. Run:  python gesture_controller.py
  2. During the 5-second countdown:
       - CLICK ON YOUR GAME WINDOW
       - then hold your open hand still where it feels comfortable
         (that spot becomes the CENTRE of your joystick)
  3. Move your hand a little away from the centre:
         left  -> LEFT arrow     right -> RIGHT arrow
         up    -> UP arrow       down  -> DOWN arrow
     The key is HELD while your hand is there, and let go when you come back.
  4. Hand gestures press other keys - see the GESTURES list below.
     Pinch (touch thumb + index finger)  -> SPACE

ADD YOUR OWN GESTURE in 2 steps:
  1. Write a function that returns True when the hand makes your gesture
     (see is_pinch, is_peace ... below for examples)
  2. Add one line to the GESTURES list:   is_my_gesture: "x",
  That's it - pressing, holding and releasing the key is automatic.

Stop: click the webcam window and press Q (or Ctrl+C in the terminal).

Mac: the first time, allow "Accessibility" for Terminal / VS Code in
System Settings > Privacy & Security > Accessibility, or no keys will be pressed.
"""
import math
import time

import cv2
from pynput.keyboard import Controller, Key

from hand_tracker import HandTracker

DEAD_ZONE = 0.08      # how far (fraction of screen width) to move before a key is pressed
RELEASE_ZONE = 0.05   # come back closer than this to let go (stops flickering at the edge)
COUNTDOWN = 5         # seconds to click your game and hold your hand still
PREVIEW_W = 480       # width of the small webcam window

ARROWS = {"left": Key.left, "right": Key.right, "up": Key.up, "down": Key.down}


# =====================================================================
#  GESTURES - each function returns True while the hand makes that shape.
#  Hand points: 0 = wrist, 4 = thumb tip, 8 = index tip, 12 = middle tip,
#               16 = ring tip, 20 = pinky tip, 9 = middle of the palm
# =====================================================================
def is_pinch(hand):
    """Thumb tip (4) touching index tip (8)? Compared with hand size, so distance doesn't matter."""
    hand_size = math.dist(hand[0], hand[9])          # wrist -> middle of palm
    touching = math.dist(hand[4], hand[8]) < hand_size * 0.35
    index_out = math.dist(hand[8], hand[9]) > hand_size * 0.5   # not curled into a fist
    return touching and index_out


# ---------- helpers: which fingers are straight? ----------
def fingers_up(hand):
    """[index, middle, ring, pinky] -> True if that finger is straight.
    A finger is straight when its tip is further from the wrist than its middle joint."""
    return [math.dist(hand[tip], hand[0]) > math.dist(hand[pip], hand[0]) * 1.1
            for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]]


def fingers_folded(hand):
    """Index, middle, ring and pinky all folded."""
    return not any(fingers_up(hand))


def thumb_out(hand):
    """Thumb sticking out (not tucked into the palm)."""
    return math.dist(hand[4], hand[9]) > math.dist(hand[3], hand[9]) * 1.1


# ---------- ready-made gestures (map any of them in the GESTURES list) ----------
def is_thumbs_up(hand):
    """👍 Thumb pointing up, other 4 fingers folded."""
    thumb_up = hand[4][1] < hand[3][1] < hand[2][1] and hand[4][1] < hand[5][1]
    return thumb_up and fingers_folded(hand)


def is_thumbs_down(hand):
    """👎 Thumb pointing down, other 4 fingers folded."""
    thumb_down = hand[4][1] > hand[3][1] > hand[2][1] and hand[4][1] > hand[17][1]
    return thumb_down and fingers_folded(hand)


def is_fist(hand):
    """✊ All fingers folded, thumb tucked in."""
    return fingers_folded(hand) and not thumb_out(hand)


def is_open_palm(hand):
    """✋ All 4 fingers straight."""
    return all(fingers_up(hand))


def is_point(hand):
    """☝️ Only the index finger straight (and not pinching)."""
    return fingers_up(hand) == [True, False, False, False] and not is_pinch(hand)


def is_peace(hand):
    """✌️ Index + middle straight."""
    return fingers_up(hand) == [True, True, False, False]


def is_three(hand):
    """🤟 Index + middle + ring straight."""
    return fingers_up(hand) == [True, True, True, False]


def is_rock(hand):
    """🤘 Index + pinky straight."""
    return fingers_up(hand) == [True, False, False, True]


def is_call_me(hand):
    """🤙 Thumb + pinky out, the rest folded."""
    return fingers_up(hand) == [False, False, False, True] and thumb_out(hand)


def is_ok(hand):
    """👌 Thumb touching index, other 3 fingers straight. (This also counts as a pinch!)"""
    return is_pinch(hand) and fingers_up(hand)[1:] == [True, True, True]


# =====================================================================
#  GESTURE -> KEY.  Add one line here for every new gesture!
#  Keys: a letter like "k", or Key.space, Key.enter, Key.shift, Key.esc ...
# =====================================================================
GESTURES = {
    is_pinch: Key.space,

    # Ready-made gestures. To use one: remove the # and type the key you want.
    # is_thumbs_up:   "",        # 👍
    # is_thumbs_down: "",        # 👎
    # is_fist:        "",        # ✊
    # is_open_palm:   "",        # ✋
    # is_point:       "",        # ☝️
    # is_peace:       "",        # ✌️
    # is_three:       "",        # 🤟  (3 fingers)
    # is_rock:        "",        # 🤘
    # is_call_me:     "",        # 🤙
    # is_ok:          "",        # 👌  (also counts as pinch)
    #
    # Example:  is_thumbs_up: "k",      or      is_fist: Key.enter,
}


def key_label(key):
    return str(key).replace("Key.", "").upper() if not isinstance(key, str) else key.upper()


def wanted_arrows(palm, centre, w, pressed):
    """Which arrows should be held, given where the palm is compared with the centre."""
    dx = (palm[0] - centre[0]) / w                   # + = right of centre
    dy = (palm[1] - centre[1]) / w                   # + = below centre (y grows DOWN)
    wanted = set()
    for name, offset, sign in [("right", dx, 1), ("left", dx, -1), ("down", dy, 1), ("up", dy, -1)]:
        distance = offset * sign
        limit = RELEASE_ZONE if name in pressed else DEAD_ZONE   # easier to stay than to start
        if distance > limit:
            wanted.add(name)
    return wanted


def main():
    keyboard = Controller()
    tracker = HandTracker(max_hands=1)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise SystemExit("Could not open the webcam.")

    window = "Gesture Controller"
    cv2.namedWindow(window)
    try:
        cv2.setWindowProperty(window, cv2.WND_PROP_TOPMOST, 1)   # keep the preview on top
    except cv2.error:
        pass

    pressed = set()          # arrow keys currently held down
    gestures_on = set()      # gesture functions whose key is currently held down
    centre = None
    recent_palms = []        # palm positions during the countdown (to find the centre)
    start = time.time()
    print(f"Click on your game window, then hold your hand still for {COUNTDOWN} seconds...")

    def release_all():
        for name in list(pressed):
            keyboard.release(ARROWS[name])
        pressed.clear()
        for gesture in list(gestures_on):
            keyboard.release(GESTURES[gesture])
        gestures_on.clear()

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            hands = tracker.find_hands(frame)
            hand = hands[0] if hands else None
            counting_down = time.time() - start < COUNTDOWN

            # ---------- 1. COUNTDOWN: learn where the centre is ----------
            if counting_down:
                if hand:
                    recent_palms = (recent_palms + [hand[9]])[-15:]      # last ~0.5 s
            elif centre is None:
                if recent_palms:
                    centre = (sum(p[0] for p in recent_palms) // len(recent_palms),
                              sum(p[1] for p in recent_palms) // len(recent_palms))
                else:
                    centre = (w // 2, h // 2)                            # no hand seen: use middle
                print(f"Centre set at {centre}. Play!")

            # ---------- 2. PLAY: hand position -> arrow keys, pinch -> space ----------
            if centre is not None:
                if hand is None:
                    release_all()                                        # hand lost: let go of everything
                else:
                    wanted = wanted_arrows(hand[9], centre, w, pressed)
                    for name in wanted - pressed:                        # newly needed -> press
                        keyboard.press(ARROWS[name])
                        print("press", name.upper())
                    for name in pressed - wanted:                        # not needed -> release
                        keyboard.release(ARROWS[name])
                    pressed.clear()
                    pressed.update(wanted)

                    for gesture, key in GESTURES.items():                # every gesture in the list
                        if not key:                                      # no key typed yet -> skip
                            continue
                        making_it = gesture(hand)
                        if making_it and gesture not in gestures_on:     # gesture started -> press
                            keyboard.press(key)
                            gestures_on.add(gesture)
                            print("press", key_label(key))
                        elif not making_it and gesture in gestures_on:   # gesture ended -> release
                            keyboard.release(key)
                            gestures_on.discard(gesture)

            # ---------- 3. DRAW the preview ----------
            if hand:
                tracker.draw(frame, [hand])
                cv2.circle(frame, hand[9], 14, (0, 255, 0), -1)          # your "joystick knob"
            if centre is not None:
                cv2.circle(frame, centre, int(DEAD_ZONE * w), (255, 255, 0), 3)   # the neutral zone
                if hand:
                    cv2.line(frame, centre, hand[9], (0, 255, 0), 3)

            if counting_down:
                left = COUNTDOWN - int(time.time() - start)
                msg, color = f"Click game, hold hand still {left}", (0, 255, 255)
            elif hand is None:
                msg, color = "Show your hand", (0, 0, 255)
            else:
                keys = [n.upper() for n in ("up", "down", "left", "right") if n in pressed]
                keys += [key_label(GESTURES[g]) for g in gestures_on]
                msg, color = (" + ".join(keys) if keys else "centre"), (0, 255, 0)

            small = cv2.resize(frame, (PREVIEW_W, int(h * PREVIEW_W / w)))
            cv2.putText(small, msg, (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 5)
            cv2.putText(small, msg, (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
            cv2.imshow(window, small)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except KeyboardInterrupt:
        pass
    finally:
        release_all()                     # never leave a key stuck down!
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
