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
  4. Pinch (touch thumb + index finger)  -> SPACE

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


def is_pinch(hand):
    """Thumb tip (4) touching index tip (8)? Compared with hand size, so distance doesn't matter."""
    hand_size = math.dist(hand[0], hand[9])          # wrist -> middle of palm
    return math.dist(hand[4], hand[8]) < hand_size * 0.35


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
    space_down = False
    centre = None
    recent_palms = []        # palm positions during the countdown (to find the centre)
    start = time.time()
    print(f"Click on your game window, then hold your hand still for {COUNTDOWN} seconds...")

    def release_all():
        nonlocal space_down
        for name in list(pressed):
            keyboard.release(ARROWS[name])
        pressed.clear()
        if space_down:
            keyboard.release(Key.space)
            space_down = False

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

                    pinch = is_pinch(hand)
                    if pinch and not space_down:
                        keyboard.press(Key.space)
                        space_down = True
                        print("press SPACE")
                    elif not pinch and space_down:
                        keyboard.release(Key.space)
                        space_down = False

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
                if space_down:
                    keys.append("SPACE")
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
