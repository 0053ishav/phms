# PHMS Development Commands

This guide covers the common commands for working on PHMS, especially on Windows PowerShell.

## Quick rule: when do I need the virtual environment?

Activate `.venv` when you run Python tools that use PHMS dependencies or install/update those dependencies.

You do **not** need `.venv` for Git commands, editing Markdown/JSON files, or ordinary repository work.

| Task | Activate `.venv`? |
| --- | --- |
| Run the PHMS validator | Yes |
| Install or update Python dependencies | Yes |
| Run Python scripts that use project dependencies | Yes |
| `git status`, `git diff`, `git log` | No |
| `git pull`, `git fetch` | No |
| `git add`, `git commit`, `git push` | No |
| Edit Markdown, YAML, or JSON files | No |

Git commands work whether the environment is active or not. Activating `.venv` does not change how Git works.

## 1. Open the repository

```powershell
cd C:\Dev\phms
```

## 2. Activate the virtual environment

Do this before running the validator or installing Python dependencies.

```powershell
.\.venv\Scripts\Activate.ps1
```

When active, PowerShell usually shows `(.venv)` at the beginning of the prompt.

If PowerShell says the activation script cannot run because script execution is disabled, you can activate it for the current PowerShell process with:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

This process-scoped setting does not permanently change the machine's execution policy.

## 3. Install dependencies

Run these commands with `.venv` active:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Normally, you only need to install dependencies when setting up the environment or after `requirements.txt` changes.

## 4. Validate PHMS projects

Run these commands with `.venv` active, from the PHMS repository root:

```powershell
python tools/validate_phms.py examples/sample-project
python tools/validate_phms.py ..\mobile-devkit
```

The second command assumes `mobile-devkit` is located at `C:\Dev\mobile-devkit`, alongside `C:\Dev\phms`.

To validate another project, pass its directory path:

```powershell
python tools/validate_phms.py C:\path\to\your-project
```

## 5. Run automated CLI tests

Run with `.venv` active from the PHMS repository root:

```powershell
python -m unittest discover -s tests -v
```

The tests use the dependencies already installed for the validator. GitHub Actions runs this suite automatically on pushes and pull requests.

## 6. Git commands — no virtual environment needed

You can run these with or without `.venv` active.

```powershell
# Check working tree changes
git status

# Get the latest changes from the remote branch
git pull

# Review changes
git diff

# Stage changes
git add .

# Commit changes
git commit -m "Describe your change"

# Push commits
git push
```

Before editing files, it is generally sensible to run `git pull` so your local branch is up to date. If you have uncommitted changes, inspect them first and resolve any conflicts rather than blindly overwriting work.

## 7. Deactivate the virtual environment

When you are finished running Python tools, you can leave the environment:

```powershell
deactivate
```

You do not have to deactivate it before running Git commands. It is fine to leave it active while doing Git work; it is simply unnecessary for Git.

## 8. First-time setup from a fresh clone

If `.venv` does not exist yet, create it and install dependencies:

```powershell
cd C:\Dev\phms
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Then validate the sample project:

```powershell
python tools/validate_phms.py examples/sample-project
```

The `.venv/` directory is ignored by Git. Do not commit it. Each developer creates their own local environment.

## 9. After pulling changes

- If only Markdown, JSON Schema, or documentation changed, you usually do not need to reinstall dependencies.
- If `requirements.txt` changed, activate `.venv` and run:

```powershell
python -m pip install -r requirements.txt
```

- If validator code changed, activate `.venv` and rerun the validation commands.

---

**Remember:** `.venv` is for Python execution and Python dependencies. Git does not need it.