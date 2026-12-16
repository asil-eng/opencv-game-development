# Push your project to GitHub (from the terminal)

Follow the parts in order. Type the commands one at a time and press Enter after each one.
Commands are the same on **🍎 Mac (Terminal)** and **🪟 Windows (PowerShell)** unless shown separately.

- **Part 1:** one-time setup (only the first time on a computer)
- **Part 2:** push a project for the first time
- **Part 3:** push your changes later
- **Part 4:** put your game online with GitHub Pages
- **Part 5:** common problems

You need a **GitHub account**. Make one at https://github.com if you don't have one.

---

## Part 1 — One-time setup

### 1.1 Check that git is installed
```bash
git --version
```
- Shows `git version 2.x`? Go to 1.2.
- **Mac:** if a pop-up asks to install "command line developer tools", click **Install**, wait, then run it again.
- **Windows:** if `git` is not recognised, run `winget install Git.Git`, then close and reopen PowerShell.

### 1.2 Tell git your name and email
Use the **same email as your GitHub account**.
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

### 1.3 Install the GitHub CLI (it logs you in to GitHub)
**🍎 Mac:** download and install the macOS package from **https://cli.github.com**
(or, if you use Homebrew: `brew install gh`)

**🪟 Windows:**
```powershell
winget install GitHub.cli
```
Close and reopen the terminal afterwards. Check it worked:
```bash
gh --version
```

### 1.4 Log in to GitHub
```bash
gh auth login
```
Choose these answers with the arrow keys and Enter:
1. **GitHub.com**
2. **HTTPS**
3. **Yes** (authenticate Git with your GitHub credentials)
4. **Login with a web browser**

It shows a **one-time code**. Press Enter, your browser opens: paste the code and click **Authorize**.
Back in the terminal you'll see `✓ Logged in as <your-username>`.

✅ Part 1 is done for good on this computer.

---

## Part 2 — Push a project for the first time

### 2.1 Go into your project folder
```bash
cd path/to/your-project
```
Tip: type `cd ` (with a space), then **drag the folder** into the terminal window and press Enter.

Check you're in the right place — you should see your files (e.g. `index.html`):
- **Mac:** `ls`
- **Windows:** `dir`

### 2.2 Turn the folder into a git project
```bash
git init -b main
```

### 2.3 Save a first snapshot (a "commit")
```bash
git add .
git commit -m "First version of my game"
```
- `git add .` = pick **all** files in the folder
- `git commit -m "..."` = save them with a short message

### 2.4 Create the GitHub repository and upload — one command
```bash
gh repo create my-game --public --source . --push
```
Change `my-game` to your project's name (no spaces — use `-` instead).

You'll see `✓ Created repository <your-username>/my-game on GitHub` and your files are uploaded.
Open it in the browser:
```bash
gh repo view --web
```

<details>
<summary><b>Without the GitHub CLI (website + git only)</b></summary>

1. On github.com click **+ → New repository**, type a name, choose **Public**,
   and **do NOT** tick "Add a README". Click **Create repository**.
2. Copy the repository link (e.g. `https://github.com/your-username/my-game.git`), then run:
   ```bash
   git remote add origin https://github.com/your-username/my-game.git
   git push -u origin main
   ```
</details>

---

## Part 3 — Push your changes later

Every time you change your game and want GitHub updated, run these **three** commands
from inside the project folder:

```bash
git add .
git commit -m "Describe what you changed"
git push
```

Example messages: `"Added hand control"`, `"Made the snake faster"`, `"Fixed game over screen"`.

Useful checks:
```bash
git status      # what changed and what's not saved yet
git log --oneline   # list of your commits
```

---

## Part 4 — Put your game online with GitHub Pages

Make sure your main page is called **`index.html`** and sits at the top level of the project
(next to `gesture-control.js` if you use hand control).

1. Open your repository on github.com (`gh repo view --web`).
2. Click **Settings** → **Pages** (left menu).
3. Under **Build and deployment → Source** choose **Deploy from a branch**.
4. Under **Branch** choose **`main`** and **`/ (root)`**, then click **Save**.
5. Wait 1–2 minutes and refresh. Your link appears at the top:
   ```
   https://<your-username>.github.io/<repo-name>/
   ```

Every `git push` (Part 3) updates the website automatically after a minute or two.
If you still see the old version, press **Cmd + Shift + R** (Mac) or **Ctrl + Shift + R** (Windows).

---

## Part 5 — Common problems

| Message | What it means → fix |
|---|---|
| `fatal: not a git repository` | You're not in your project folder → `cd` into it (Part 2.1). |
| `Author identity unknown` / `Please tell me who you are` | Do Part 1.2 (name and email), then commit again. |
| `nothing to commit, working tree clean` | Nothing changed since your last commit. Save your file in the editor first. |
| `src refspec main does not match any` | You haven't made a commit yet → do Part 2.3. |
| `Password authentication is not supported` / `Authentication failed` | GitHub doesn't accept your normal password in the terminal → run `gh auth login` (Part 1.4) and push again. |
| `remote origin already exists` | This folder is already linked to a repository → just use `git push`. |
| `GraphQL: Name already exists on this account` | You already have a repository with that name → pick another name in Part 2.4. |
| `rejected ... (fetch first)` | GitHub has changes you don't have (e.g. you edited on the website) → run `git pull --rebase` then `git push`. |
| GitHub Pages shows **404** | Main file isn't named `index.html`, or it's inside a subfolder. Also wait 2 minutes after saving the Pages settings. |
| Camera doesn't work on the website | Click the icon left of the address bar → **Camera: Allow**, then reload. |
