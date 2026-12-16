# Game Development with OpenCV — "Your Body is the Controller"

A ~2 hour hands-on session. Students go from opening a webcam to building two
playable games controlled by their hands. No objects or extra hardware needed.

---

## 1. Setup (send this to students BEFORE the session)

👉 **Full step-by-step setup for Mac and Windows: [SETUP.md](SETUP.md)**

👉 **How to push a project to GitHub and publish it with GitHub Pages: [GITHUB_GUIDE.md](GITHUB_GUIDE.md)**

Short version:

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt   # opencv-python, mediapipe, numpy
python step1_webcam.py            # should show your webcam; press Q to quit
```

- **Mac:** the first run asks for camera access for Terminal / VS Code. Allow it
  (System Settings → Privacy & Security → Camera), then restart the terminal.
- `hand_landmarker.task` (the hand-tracking AI model, 7.5 MB) is included. If it
  is missing, `hand_tracker.py` downloads it automatically on first run.
- MediaPipe prints some `INFO:` / `W0000` log lines on start-up. They are harmless.

---

## 2. Files — run them in this order

| File | Concept | Time |
|---|---|---|
| `step1_webcam.py` | Read webcam, mirror, show. **The loop = game loop** | 10 min |
| `step1_webcam_experiments.py` | Optional: filters and live changes for Step 1 | — |
| `step2_drawing.py` | Coordinates, BGR colours, shapes, text, moving + bouncing ball, FPS | 15 min |
| `step3_hand_tracking.py` | MediaPipe 21 hand landmarks, fingertip, finger counting | 15 min |
| `game1_catch.py` | **Game 1:** move your hand to steer the paddle and catch falling balls | 20 min |
| `game2_balloon_pop.py` | **Game 2:** pop balloons with your fingertip, avoid bombs, 30 s timer | 25 min |
| `hand_tracker.py` | Helper used by step 3 + both games (open it to explain, don't type it) | — |
| `live.py` | Optional: `python live.py <file>` restarts the file every time you save | — |
| `gesture_controller.py` | **Bonus:** your hand is a joystick → arrow keys + pinch = SPACE. Plays ANY arrow-key game (Chrome Dino, Subway Surfers, racing). `python gesture_controller.py` | 15 min |

---

## 3. Session flow and talking points

**0–10 min · Hook**
Run `game2_balloon_pop.py` first, before explaining anything. Get a volunteer to
play on the projector, then say: *"By the end of today you'll build this."*

**10–35 min · OpenCV basics (step 1, step 2)**
- An image is just a NumPy array: `frame.shape → (height, width, 3)`.
- `(0, 0)` is the **top-left**; y goes **down**.
- Colours are **BGR**, not RGB. (Ask: "why is my red ball blue?")
- Every game is **INPUT → UPDATE → DRAW**, repeated ~30 times a second.
  Point out those three comment headers in every file.

**35–50 min · Hand tracking (step 3)**
- An AI model (MediaPipe) finds 21 points on each hand. No object needed.
- Draw the 21-landmark hand on the board. Index tip = **8**, thumb tip = **4**, palm centre = **9**.
- Finger counting: "tip higher than knuckle = finger up" (smaller y!).

**50–75 min · Game 1 (catch)**
- The palm's x position (point 9) moves the paddle.
- Game 1 concepts: lists of objects, collision, lives, difficulty scaling,
  game over and restart.
- **Smoothing** line `paddle += (target - paddle) * 0.4`: change 0.4 to 1.0 and
  to 0.1 live and let them feel the difference.

**75–110 min · Game 2 (balloon pop)**
- Now the **index fingertip** (point 8) is the controller, and two hands work.
- Collision = **distance** < radius → `math.dist(finger, balloon) < r`.
  This usually gets an "aha".
- Time-based timer (`time.time()`) vs frame-based. Why does it matter? (FPS varies.)

**110–120 min · Challenges and wrap-up**

---

## 4. Challenges for students (pick one)

**Easy**
- Change colours, sizes, speeds, or the game length.
- Show a high score that survives pressing R.

**Medium**
- Game 1: add a "bomb" ball that costs a life if caught.
- Game 2: a "golden balloon" worth 5 points that moves twice as fast.
- Game 2: pop only when **pinching** (thumb tip 4 close to index tip 8).
- Add a combo multiplier for popping several in a row quickly.

**Hard**
- Two-player Game 2: left half vs right half of the screen, separate scores.
- Rock-paper-scissors vs the computer using `count_fingers()` from step 3.
- Draw on air: leave a trail wherever your index finger goes ("air painter").
- Add sound with `pygame.mixer` when a balloon pops.

---

## 5. Troubleshooting (keep this open during class)

| Problem | Fix |
|---|---|
| `Could not open the webcam` | Camera permission (Mac), or another app (Zoom/Teams) is using it. Try `VideoCapture(1)`. |
| Window freezes / doesn't appear | `cv2.waitKey(1)` must be inside the loop. |
| Hand not found | Show your whole hand, palm to the camera, with light in the room (not a bright window behind you). |
| Hand tracking fails completely | In Game 1 press **M** → mouse control. The game still works for teaching. |
| `pip install mediapipe` fails | Python version too new or too old for MediaPipe. Use Python 3.10–3.12 in the venv. |
| Hand tracking slow | Close other apps. Use `HandTracker(max_hands=1)`. |
| `AttributeError: mediapipe has no attribute 'solutions'` | Old tutorials use `mp.solutions`, which newer MediaPipe removed. Our `hand_tracker.py` uses the new Tasks API. |

---

## 6. Night-before checklist

- [ ] Run every file on the **actual laptop** you'll present from.
- [ ] Camera permission granted for the terminal / editor you'll use.
- [ ] Check the room lighting: good light, no bright window behind you.
- [ ] Record a 30-second screen video of both games as a backup.
- [ ] Increase the terminal/editor font size for the projector.
- [ ] Share the folder (zip / GitHub) with students.

---

## 7. Extras

`extras/` holds older versions of Step 3 and Game 1. They're optional.

- Colour tracking: `step3_color_tracker.py`, `game1_catch_color.py` (needs a brightly coloured object)
- Face tracking: `step3_face_tracker.py`, `game1_catch_face.py` (OpenCV's built-in face detector)
- Gesture controller with per-game profiles and swipes: `gesture_controller_profiles.py`

---

## 8. Web version: hand control for any HTML game

`web/gesture-control.js` adds hand control to **any keyboard web game**, with no changes to the game's code.

1. Copy `web/gesture-control.js` next to the game's HTML file.
2. Add one line just before `</body>`:
   ```html
   <script src="gesture-control.js"></script>
   ```
3. Open the game on **GitHub Pages**, or locally with `python -m http.server` → `http://localhost:8000`.
   (Double-clicking the HTML file may block the camera.)

Hand = joystick → arrow keys. Pinch = SPACE. Click the webcam box to reset the centre.
Other keys and gestures: edit `SETTINGS` and `GESTURES` at the top of `gesture-control.js`.

Try it: `web/demo-snake.html` is a normal keyboard Snake game with that one line added.
