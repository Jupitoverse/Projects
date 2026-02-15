# Push All Projects to GitHub

Follow these steps to upload this entire **Projects** folder to GitHub.

## 1. Create a new repository on GitHub (if you don’t have one)

1. Go to [https://github.com/new](https://github.com/new)
2. Set **Repository name** (e.g. `Projects` or `MyProjects`)
3. Choose **Public** or **Private**
4. **Do not** add a README, .gitignore, or license (this folder already has content)
5. Click **Create repository**

## 2. Open terminal in this folder

- In Cursor/VS Code: Terminal → New Terminal (folder should be `Projects`)
- Or in PowerShell: `cd "C:\Users\abhisha3\Desktop\Projects"`

## 3. Run these commands

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your GitHub username and repo name.

```powershell
# Add GitHub as remote (only if you haven’t already)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# If you already have an 'origin' remote and want to change it:
# git remote set-url origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Stage all files
git add .

# Commit
git commit -m "Upload all projects"

# Push (use 'main' or 'master' depending on your default branch)
git branch -M main
git push -u origin main
```

## 4. If Git asks for credentials

- **Username:** your GitHub username  
- **Password:** use a **Personal Access Token** (not your GitHub password)  
  - Create one: GitHub → Settings → Developer settings → Personal access tokens → Generate new token  
  - Give it at least `repo` scope

## What gets uploaded

- Everything under `Projects` that is **not** ignored by `.gitignore`, including:
  - **Annotation Studio V1** (Data Annotation)
  - **Label Studio**, **AI Project**, **RAG Project**, **DOX**, etc.
- Ignored (not uploaded): `node_modules/`, `__pycache__/`, `venv/`, `.env`, `*.db`, `dist/`, etc.

## One-line script (after setting your repo URL)

You can run `push-to-github.ps1` after editing the `$repoUrl` line with your repo URL.
