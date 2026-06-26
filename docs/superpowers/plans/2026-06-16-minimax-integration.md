# MiniMax Multi-modal Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement MiniMax VLM integration to analyze video frames.

**Architecture:** Create a `MiniMaxService` that uses `httpx` to send images to the MiniMax VLM API (`abab6.5g-chat`) and returns the analysis.

**Tech Stack:** Python, httpx, pydantic-settings, pytest, pytest-asyncio

---

### Task 1: MiniMax Service Implementation

**Files:**
- Create: `server/app/services/minimax_service.py`
- Test: `tests/backend/test_minimax.py`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock
from server.app.services.minimax_service import MiniMaxService

@pytest.mark.asyncio
async def test_analyze_frames_success(tmp_path):
    # Setup dummy image
    img_path = tmp_path / "test.jpg"
    img_path.write_bytes(b"dummy image data")
    
    service = MiniMaxService()
    
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Analysis result"}}]
    }
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        result = await service.analyze_frames([img_path], "Analyze this")
        
        assert result["choices"][0]["message"]["content"] == "Analysis result"
        mock_post.assert_called_once()
        # Verify payload structure
        args, kwargs = mock_post.call_args
        payload = kwargs["json"]
        assert payload["model"] == "abab6.5g-chat"
        assert payload["messages"][0]["role"] == "user"
        assert payload["messages"][0]["content"][0]["text"] == "Analyze this"
        assert "image_url" in payload["messages"][0]["content"][1]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/backend/test_minimax.py -v`
Expected: FAIL (ModuleNotFoundError or ImportError)

- [ ] **Step 3: Implement MiniMaxService**

```python
import base64
import httpx
from pathlib import Path
from server.app.core.config import settings

class MiniMaxService:
    def __init__(self):
        self.api_url = "https://api.minimax.chat/v1/text/chatcompletion_v2"
        self.model = "abab6.5g-chat"

    def _encode_image(self, image_path: Path) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    async def analyze_frames(self, frame_paths: list[Path], prompt: str) -> dict:
        messages = [{"role": "user", "content": [{"type": "text", "text": prompt}]}]
        
        for path in frame_paths:
            base64_image = self._encode_image(path)
            messages[0]["content"].append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}"
                }
            })

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7
        }

        headers = {
            "Authorization": f"Bearer {settings.MINIMAX_API_KEY}",
            "Content-Type": "application/json"
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(self.api_url, json=payload, headers=headers, timeout=60.0)
            response.raise_for_status()
            return response.json()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/backend/test_minimax.py -v`
Expected: PASS

- [ ] **Step 5: Verify async handling and error raising**

- [ ] **Step 6: Commit**

```bash
git add server/app/services/minimax_service.py tests/backend/test_minimax.py
git commit -m "feat: implement MiniMax multi-modal integration"
```
