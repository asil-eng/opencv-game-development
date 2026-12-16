# Setup — do this BEFORE the class

Follow the steps for your computer: **🍎 Mac** or **🪟 Windows**.
Type the commands one at a time and press Enter after each one.

You need:
- A laptop with a **webcam** (a built-in camera is fine)
- **Internet** (to download about 100 MB of libraries)
- About **15 minutes**

---

## 🍎 Mac

Open **Terminal** (press `Cmd + Space`, type `Terminal`, press Enter).

### Step 1 — Check that Python is installed
```bash
python3 --version
```
- If it shows `Python 3.x.x`, go to Step 2.
- If not, download and install Python from **https://www.python.org/downloads/**, then close Terminal, open it again, and repeat this step.

### Step 2 — Download the project
```bash
git clone https://github.com/asil-eng/opencv-game-development.git
cd opencv-game-development
```
- If the Mac asks to install **"command line developer tools"**, click **Install**, wait for it to finish, and run the commands again.
- No git? Download the ZIP instead: open the link above, click **Code → Download ZIP**, unzip it, then in Terminal type `cd ` (with a space), drag the unzipped folder into the Terminal window, and press Enter.

### Step 3 — Create a virtual environment and switch it on
```bash
python3 -m venv venv
source venv/bin/activate
```
You should now see **`(venv)`** at the start of the line.

### Step 4 — Install the libraries
```bash
pip install -r requirements.txt
```
This takes a few minutes.

> **Intel Mac only** (Apple menu → About This Mac shows "Processor: Intel"):
> use Python **3.12** and run this instead:
> ```bash
> pip install opencv-python numpy mediapipe==0.10.21
> ```

### Step 5 — Test it
```bash
python step1_webcam.py
```
- Your webcam should appear in a window. Press **Q** to quit.
- If the Mac asks for **camera access**, click **Allow**, then run the command again.
- No pop-up and no camera? Go to **System Settings → Privacy & Security → Camera**, turn on **Terminal** (or **Visual Studio Code**), then quit and reopen it.

---

## 🪟 Windows

Open **PowerShell** (press the `Windows` key, type `PowerShell`, press Enter).

### Step 1 — Check that Python is installed
```powershell
python --version
```
- If it shows `Python 3.x.x`, go to Step 2.
- If not, install it with:
  ```powershell
  winget install Python.Python.3.12
  ```
  or download it from **https://www.python.org/downloads/** and **tick "Add Python to PATH"** on the first screen of the installer.
- **Close PowerShell and open it again**, then repeat this step.

### Step 2 — Download the project
```powershell
git clone https://github.com/asil-eng/opencv-game-development.git
cd opencv-game-development
```
- If it says `git` is not recognised, install it with `winget install Git.Git`, then close and reopen PowerShell.
- No git? Download the ZIP instead: open the link above, click **Code → Download ZIP**, unzip it, and `cd` into the unzipped folder.

### Step 3 — Create a virtual environment and switch it on
```powershell
python -m venv venv
venv\Scripts\activate
```
You should now see **`(venv)`** at the start of the line.

If you get an error saying **"running scripts is disabled on this system"**, run this once, type `Y` if asked, and then activate again:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
venv\Scripts\activate
```

### Step 4 — Install the libraries
```powershell
pip install -r requirements.txt
```
This takes a few minutes.

### Step 5 — Test it
```powershell
python step1_webcam.py
```
- Your webcam should appear in a window. Press **Q** to quit.
- No camera? Close other apps that use it (Zoom, Teams, Camera app), and check
  **Settings → Privacy & security → Camera** → allow desktop apps to use the camera.

---

## ✅ You're ready if…

- `(venv)` appears at the start of your terminal line, **and**
- `python step1_webcam.py` shows your webcam.

---

## Every time you open a NEW terminal later

Steps 1–4 are done **only once**. After that, each time you open a new terminal:

**🍎 Mac**
```bash
cd opencv-game-development
source venv/bin/activate
```

**🪟 Windows**
```powershell
cd opencv-game-development
venv\Scripts\activate
```

Then, as long as that terminal stays open, just run any file:
```bash
python step1_webcam.py
python game1_catch.py
python game2_balloon_pop.py
```

### Easier: let VS Code do it automatically
1. Install **VS Code** from https://code.visualstudio.com and its **Python** extension.
2. **File → Open Folder** → choose `opencv-game-development`.
3. Press `Cmd + Shift + P` (Mac) or `Ctrl + Shift + P` (Windows) → type **Python: Select Interpreter** → pick the one that shows **`venv`**.
4. Open a terminal with **Ctrl + `**. `(venv)` is already on. Just type `python <file>`.

---

## 🛠 Common problems

| Problem | Fix |
|---|---|
| `python: command not found` (Mac) | Use `python3` instead of `python` before the venv is switched on. |
| `'python' is not recognized` (Windows) | Python isn't on PATH. Reinstall it and tick **"Add Python to PATH"**, then reopen PowerShell. |
| `No module named cv2` or `No module named mediapipe` | You forgot to switch on the venv. Run the activate command, check that `(venv)` shows, and try again. |
| `Could not open the webcam` | Allow camera access (see Step 5), and close other apps that are using the camera. |
| `pip install` fails on `mediapipe` | On an Intel Mac, see the note in Mac Step 4. Otherwise check your internet connection and try again. |
| Lots of `INFO:` / `W0000` lines when a hand game starts | Normal. You can ignore them. |
