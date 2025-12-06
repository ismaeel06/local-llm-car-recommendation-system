# GitHub Deployment Guide

This guide will help you deploy the Local LLM Car Recommendation System to GitHub.

## 📋 Prerequisites

- Git installed on your computer
- GitHub account (free or paid)
- A terminal/command prompt

## 🚀 Step-by-Step Deployment

### Step 1: Initialize Git Repository (if not already done)

```bash
cd d:\locallm_car_recommendation_system
git init
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### Step 2: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `locallm-car-recommendation-system`
3. Description: `A privacy-first, offline car recommendation system using local LLM`
4. Choose:
   - **Public** (to share with others) or **Private** (for personal use)
   - ✅ Add a README (optional - we have one)
   - ✅ Add .gitignore (select Python)
5. Click "Create repository"

### Step 3: Add Remote Repository

Copy the HTTPS URL from your GitHub repository (looks like: `https://github.com/YOUR_USERNAME/locallm-car-recommendation-system.git`)

```bash
git remote add origin https://github.com/YOUR_USERNAME/locallm-car-recommendation-system.git
git branch -M main
```

### Step 4: Stage and Commit Files

```bash
# Stage all files
git add .

# Check what will be committed
git status

# Create initial commit
git commit -m "Initial commit: Local LLM Car Recommendation System

- Core recommendation engine with hybrid LLM + rule-based extraction
- Streamlit web interface for conversational preference collection
- SQLite database with 9,179+ vehicle listings
- Deterministic 6-factor scoring system
- Support for Pakistani car market (Lac/Million PKR)"
```

### Step 5: Push to GitHub

```bash
git push -u origin main
```

You'll be prompted to authenticate:
- **Option A:** Use GitHub CLI (recommended)
  ```bash
  gh auth login
  ```
- **Option B:** Use Personal Access Token (PAT)
  - Go to https://github.com/settings/tokens
  - Click "Generate new token"
  - Select scopes: `repo`, `workflow`
  - Copy token and use as password when prompted

### Step 6: Verify Upload

Visit: `https://github.com/YOUR_USERNAME/locallm-car-recommendation-system`

You should see all your files uploaded!

## 📁 Important Files for GitHub

Your repository should include:

- ✅ **README.md** - Project overview (already present)
- ✅ **ARCHITECTURE.md** - System architecture (already present)
- ✅ **SETUP.md** - Installation guide (already present)
- ✅ **requirements.txt** - Python dependencies (already present)
- ✅ **.gitignore** - Files to exclude (should exist)
- ✅ **.github/workflows/python-app.yml** - CI/CD pipeline (created)
- ✅ **LICENSE** - Choose one (optional but recommended)

## 📝 Recommended: Add a LICENSE

Create `LICENSE` file:

```bash
# Add MIT License (most popular for open source)
# Copy from: https://opensource.org/licenses/MIT
```

Or use GitHub's interface to add license during repo creation.

## 🔄 Regular Updates

### After Making Changes Locally

```bash
# Check what changed
git status

# Stage changes
git add .

# Commit with meaningful message
git commit -m "Feature: Improved extraction prompts for budget ranges"

# Push to GitHub
git push origin main
```

### Create Branches for Features

```bash
# Create new branch
git checkout -b feature/better-scoring

# Make changes, commit, and push
git add .
git commit -m "Feature: Add 7-factor scoring system"
git push origin feature/better-scoring

# On GitHub, create Pull Request and merge when ready
```

## 🐛 Fixing Mistakes

### If you committed something you shouldn't have:

```bash
# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (remove changes)
git reset --hard HEAD~1

# Remove sensitive files from git history
git rm --cached .env
echo ".env" >> .gitignore
git commit -m "Remove .env file"
```

## 🛡️ Security Best Practices

1. **Never commit secrets:**
   - `.env` file should be in `.gitignore` ✅ (already configured)
   - Use `.env.example` to show required variables

2. **Protect main branch:**
   - Settings → Branches → Add rule for `main`
   - Require pull request reviews before merging
   - Require status checks to pass

3. **Enable GitHub Security:**
   - Settings → Security & Analysis → Enable all features
   - Dependabot alerts for vulnerable dependencies

## 📊 GitHub Features to Enable

### 1. **GitHub Pages** (for website showcase)
- Settings → Pages
- Source: Deploy from a branch
- Branch: `main`, folder: `/docs` or `/website`
- (Optional: for Next.js showcase website)

### 2. **GitHub Actions** (CI/CD)
- Already set up with `.github/workflows/python-app.yml`
- Runs tests on every push/PR
- Check "Actions" tab to see build status

### 3. **GitHub Releases**
```bash
git tag -a v1.0.0 -m "Initial release"
git push origin v1.0.0
# Then create release on GitHub with release notes
```

### 4. **GitHub Discussions** (Community)
- Settings → Discussions → Enable
- Let users ask questions and discuss

## 🔗 Helpful Links

- **GitHub Docs:** https://docs.github.com
- **Git Basics:** https://git-scm.com/doc
- **Markdown Guide:** https://www.markdownguide.org
- **Choose License:** https://choosealicense.com
- **GitHub CLI:** https://cli.github.com

## 📌 Common Commands Cheat Sheet

```bash
# Clone repository
git clone https://github.com/USERNAME/locallm-car-recommendation-system.git

# Check status
git status

# View commit history
git log --oneline

# Switch branches
git checkout branch-name

# Create and switch to new branch
git checkout -b feature-name

# Merge branch to main
git checkout main
git merge feature-name

# View remote repositories
git remote -v

# Update local from remote
git pull origin main

# Push specific branch
git push origin branch-name
```

## ✅ After Deployment Checklist

- [ ] Repository is on GitHub
- [ ] All files are uploaded
- [ ] README is visible and formatted correctly
- [ ] `.env` file is NOT in repository (in .gitignore)
- [ ] GitHub Actions workflow is running
- [ ] Repository description is filled
- [ ] Topics are added (ai, llm, car-recommendation, python)
- [ ] Website/showcase is visible (if using GitHub Pages)

## 🎉 Next Steps

1. **Share your project:** Add link to your resume/portfolio
2. **Get feedback:** Open issues/discussions for community input
3. **Documentation:** Keep README updated as you add features
4. **Contribute:** Consider making it open source for community contributions
5. **CI/CD:** Monitor GitHub Actions for automated testing

## ⚠️ Troubleshooting

### "fatal: 'origin' does not appear to be a 'git' repository"
```bash
git remote add origin https://github.com/YOUR_USERNAME/repo-name.git
```

### "Permission denied (publickey)"
- Use HTTPS instead of SSH
- Or set up SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### "Git large file storage (LFS) is required"
- Commit CSV file with LFS:
```bash
git lfs install
git lfs track "*.csv"
git add .gitattributes
```

### Files not showing on GitHub
```bash
# Force add ignored files
git add -f filename

# Or clear cache
git rm -r --cached .
git add .
git commit -m "Fix: Rebuild tracking"
```

---

**Questions?** Check GitHub documentation or create an issue in your repository!
