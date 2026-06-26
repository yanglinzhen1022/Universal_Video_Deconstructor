# Code Quality Improvements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Improve code quality by updating configuration handling, adopting modern FastAPI patterns, and ensuring proper Python package structure.

**Architecture:**
- Update `Settings` to use Pydantic v2 `model_config`.
- Use `pathlib.Path` for all path-related operations in `Settings`.
- Use FastAPI `lifespan` context manager for startup tasks (directory creation).
- Add `__init__.py` files for proper package discovery.

**Tech Stack:** FastAPI, Pydantic v2, Python 3.

---

### Task 1: Project Metadata & Git Configuration

**Files:**
- Create: `.gitignore`

- [ ] **Step 1: Create .gitignore**

Write the following content to `.gitignore` in the project root:
```text
# Python
__pycache__/
*.py[cod]
*$py.class
.venv/
env/
venv/
ENV/

# Environment variables
.env

# Project specific
uploads/
frames/

# macOS
.DS_Store

# IDEs
.vscode/
.idea/
```

- [ ] **Step 2: Commit**

```bash
git add .gitignore
git commit -m "chore: add .gitignore"
```

### Task 2: Refactor Configuration

**Files:**
- Modify: `server/app/core/config.py`

- [ ] **Step 1: Update Settings to Pydantic v2 and pathlib**

Replace the content of `server/app/core/config.py` with:
```python
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MINIMAX_API_KEY: str
    MINIMAX_GROUP_ID: str
    PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent.parent
    UPLOAD_DIR: Path = PROJECT_ROOT / "uploads"
    FRAME_DIR: Path = PROJECT_ROOT / "frames"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
```

- [ ] **Step 2: Commit**

```bash
git add server/app/core/config.py
git commit -m "refactor: update config to Pydantic v2 and pathlib"
```

### Task 3: Refactor Main Application

**Files:**
- Modify: `server/main.py`

- [ ] **Step 1: Use lifespan context manager**

Replace the content of `server/main.py` with:
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from server.app.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure directories exist on startup
    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    settings.FRAME_DIR.mkdir(parents=True, exist_ok=True)
    yield

app = FastAPI(title="CatAI Studio API", lifespan=lifespan)

@app.get("/health")
def health_check():
    return {"status": "ok"}
```

- [ ] **Step 2: Commit**

```bash
git add server/main.py
git commit -m "refactor: use FastAPI lifespan context manager"
```

### Task 4: Establish Python Package Structure

**Files:**
- Create: `server/__init__.py`
- Create: `server/app/__init__.py`
- Create: `server/app/core/__init__.py`
- Create: `server/app/api/__init__.py`
- Create: `server/app/services/__init__.py`
- Create: `server/app/utils/__init__.py`

- [ ] **Step 1: Create __init__.py files**

Run the following command:
```bash
touch server/__init__.py \
      server/app/__init__.py \
      server/app/core/__init__.py \
      server/app/api/__init__.py \
      server/app/services/__init__.py \
      server/app/utils/__init__.py
```

- [ ] **Step 2: Commit**

```bash
git add server/__init__.py server/app/__init__.py server/app/core/__init__.py server/app/api/__init__.py server/app/services/__init__.py server/app/utils/__init__.py
git commit -m "chore: add __init__.py files for package structure"
```
