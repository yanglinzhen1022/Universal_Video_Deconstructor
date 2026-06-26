# CatAI Studio Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up the foundation for CatAI Studio including configuration management and a basic FastAPI application.

**Architecture:** Use Pydantic Settings for type-safe configuration and FastAPI for the web framework. Organize code under `server/app` with a clear separation of concerns.

**Tech Stack:** FastAPI, Pydantic Settings, Python 3.10+, Pytest, HTTPX.

---

### Task 1: Environment Configuration

**Files:**
- Create: `.env`

- [ ] **Step 1: Create .env template**

```text
MINIMAX_API_KEY=your_key_here
MINIMAX_GROUP_ID=your_group_id_here
```

- [ ] **Step 2: Commit**

```bash
git add .env
git commit -m "feat: add .env template"
```

### Task 2: Pydantic Settings

**Files:**
- Create: `server/app/core/config.py`
- Test: `tests/backend/test_config.py`

- [ ] **Step 1: Write the failing test for configuration**

```python
import os
from server.app.core.config import Settings

def test_settings_load_from_env():
    # Setup mock env
    os.environ["MINIMAX_API_KEY"] = "test_key"
    os.environ["MINIMAX_GROUP_ID"] = "test_group"
    
    settings = Settings()
    assert settings.MINIMAX_API_KEY == "test_key"
    assert settings.MINIMAX_GROUP_ID == "test_group"
    assert settings.UPLOAD_DIR == "uploads"
    assert settings.FRAME_DIR == "frames"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/backend/test_config.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'server.app.core.config'`

- [ ] **Step 3: Write minimal implementation for config.py**

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MINIMAX_API_KEY: str
    MINIMAX_GROUP_ID: str
    UPLOAD_DIR: str = "uploads"
    FRAME_DIR: str = "frames"

    class Config:
        env_file = ".env"

settings = Settings()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/backend/test_config.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/app/core/config.py tests/backend/test_config.py
git commit -m "feat: implement configuration management"
```

### Task 3: FastAPI Application

**Files:**
- Create: `server/main.py`
- Test: `tests/backend/test_main.py`

- [ ] **Step 1: Write the failing test for health check**

```python
from fastapi.testclient import TestClient
from server.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/backend/test_main.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'server.main'`

- [ ] **Step 3: Write minimal implementation for main.py**

```python
from fastapi import FastAPI
from server.app.core.config import settings
import os

app = FastAPI(title="CatAI Studio API")

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.FRAME_DIR, exist_ok=True)

@app.get("/health")
def health_check():
    return {"status": "ok"}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/backend/test_main.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/main.py tests/backend/test_main.py
git commit -m "feat: implement basic FastAPI application with health check"
```
