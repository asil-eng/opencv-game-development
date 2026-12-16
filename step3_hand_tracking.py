"""
STEP 3 - Hand tracking with MediaPipe (no coloured object needed!)
==================================================================
A pretrained AI model finds 21 points on each hand. We only need a few:
  * landmark 8 = index fingertip  -> our "cursor" / sword / pointer
  * comparing tip vs. knuckle heights -> how many fingers are up

Look inside hand_tracker.py to see how it works (about 40 lines).

Run:   python step3_hand_tracking.py        (press Q to quit)
"""
import math
import cv2
from hand_tracker import HandTracker, INDEX_TIP

# (tip, joint below it) for index, middle, ring, pinky
FINGERS = [(8, 6), (12, 10), (16, 14), (20, 18)]


def count_fingers(hand):
    up = 0
    for tip, joint in FINGERS:
        if hand[tip][1] < hand[joint][1]:      # smaller y = higher on screen
            up += 1
    # Thumb: is the tip further from the pinky knuckle than the thumb's joint is?
    if math.dist(hand[4], hand[17]) > math.dist(hand[3], hand[17]) * 1.1:
        up += 1
    return up


cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam.")
tracker = HandTracker(max_hands=2)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)

    hands = tracker.find_hands(frame)
    tracker.draw(frame, hands)

    for i, hand in enumerate(hands):
        x, y = hand[INDEX_TIP]
        cv2.circle(frame, (x, y), 15, (0, 255, 0), -1)               # big dot on index tip
        cv2.putText(frame, f"Hand {i + 1}: {count_fingers(hand)} fingers",
                    (15, 40 + 40 * i), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    if not hands:
        cv2.putText(frame, "Show your hand!", (15, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Step 3 - Hand tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

tracker.close()
cap.release()
cv2.destroyAllWindows()
