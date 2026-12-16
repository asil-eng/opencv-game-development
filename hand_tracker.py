"""
hand_tracker.py - a tiny wrapper around MediaPipe's Hand Landmarker
===================================================================
MediaPipe finds 21 points ("landmarks") on each hand:

        8   12  16  20        <- fingertips (8 = index tip, 4 = thumb tip)
        |   |   |   |
        7   11  15  19
        6   10  14  18
    4   5---9---13--17
     3                |
      2               |
       1-------0------+       <- 0 = wrist

Usage:
    tracker = HandTracker()
    hands = tracker.find_hands(frame)      # list of hands, each = 21 (x, y) pixel points
    if hands:
        index_tip = hands[0][8]
    tracker.draw(frame, hands)

The model file (hand_landmarker.task, ~7.5 MB) is downloaded automatically the
first time if it is not already next to this file.
"""
import os
import time
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")

# Which landmarks to join with lines when drawing the skeleton
CONNECTIONS = [(0, 1), (1, 2), (2, 3), (3, 4),            # thumb
               (0, 5), (5, 6), (6, 7), (7, 8),            # index
               (5, 9), (9, 10), (10, 11), (11, 12),       # middle
               (9, 13), (13, 14), (14, 15), (15, 16),     # ring
               (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)]  # pinky + palm

THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP = 4, 8, 12, 16, 20


def fingers_up(hand):
    """Return [thumb, index, middle, ring, pinky] as True/False (finger raised?)."""
    import math
    # Thumb: tip further from the pinky knuckle (17) than the thumb joint (3) is
    thumb = math.dist(hand[4], hand[17]) > math.dist(hand[3], hand[17]) * 1.1
    # Other fingers: tip higher on screen (smaller y) than the joint below it
    others = [hand[tip][1] < hand[joint][1] for tip, joint in [(8, 6), (12, 10), (16, 14), (20, 18)]]
    return [thumb] + others


class HandTracker:
    def __init__(self, max_hands=2, min_confidence=0.5):
        if not os.path.exists(MODEL_PATH):
            print("Downloading hand model (one time, ~7.5 MB)...")
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)

        options = vision.HandLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO,      # VIDEO mode tracks between frames = faster
            num_hands=max_hands,
            min_hand_detection_confidence=min_confidence,
            min_tracking_confidence=min_confidence,
        )
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self._start = time.monotonic()
        self._last_ts = -1

    def find_hands(self, frame_bgr):
        """Return a list of hands; each hand is a list of 21 (x, y) pixel tuples."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)      # MediaPipe wants RGB
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # VIDEO mode needs a timestamp (ms) that always increases
        ts = int((time.monotonic() - self._start) * 1000)
        ts = max(ts, self._last_ts + 1)
        self._last_ts = ts

        result = self.landmarker.detect_for_video(image, ts)

        # Landmarks come as 0..1 fractions of the image -> convert to pixels
        h, w = frame_bgr.shape[:2]
        return [[(int(p.x * w), int(p.y * h)) for p in hand]
                for hand in result.hand_landmarks]

    @staticmethod
    def draw(frame, hands):
        for hand in hands:
            for a, b in CONNECTIONS:
                cv2.line(frame, hand[a], hand[b], (255, 255, 255), 2)
            for point in hand:
                cv2.circle(frame, point, 4, (0, 128, 255), -1)

    def close(self):
        self.landmarker.close()
