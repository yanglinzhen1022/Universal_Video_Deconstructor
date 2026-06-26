# Video Frame Extraction Service Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement a service to extract key frames from a video file using OpenCV.

**Architecture:** A stateless `VideoService` class with a method `extract_key_frames` that takes a video path and output directory, uses `cv2.VideoCapture` to read frames at regular intervals, and saves them as JPEGs.

**Tech Stack:** Python 3.10+, OpenCV (`opencv-python`), `pathlib`.

---

### Task 1: Initialize Service and Test Files

**Files:**
- Create: `server/app/services/video_service.py`
- Create: `tests/backend/test_video_process.py`

- [ ] **Step 1: Create VideoService placeholder**

```python
from pathlib import Path

class VideoService:
    def extract_key_frames(self, video_path: Path, output_dir: Path, count: int = 5) -> list[Path]:
        pass
```

- [ ] **Step 2: Create Test File with failing test**

```python
import pytest
import cv2
import numpy as np
from pathlib import Path
from server.app.services.video_service import VideoService

@pytest.fixture
def dummy_video(tmp_path):
    video_path = tmp_path / "test_video.mp4"
    # Create a simple video with 30 frames
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(str(video_path), fourcc, 10.0, (640, 480))
    for i in range(30):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, f"Frame {i}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        out.write(frame)
    out.release()
    return video_path

def test_extract_key_frames_success(dummy_video, tmp_path):
    output_dir = tmp_path / "frames"
    service = VideoService()
    count = 3
    frames = service.extract_key_frames(dummy_video, output_dir, count=count)
    
    assert len(frames) == count
    for frame_path in frames:
        assert frame_path.exists()
        assert frame_path.suffix == ".jpg"
```

- [ ] **Step 3: Run test to verify it fails**

Run: `pytest tests/backend/test_video_process.py -v`
Expected: FAIL (TypeError: 'NoneType' object is not iterable or len() error)

### Task 2: Implement Video Frame Extraction

**Files:**
- Modify: `server/app/services/video_service.py`

- [ ] **Step 1: Implement extract_key_frames**

```python
import cv2
from pathlib import Path

class VideoService:
    def extract_key_frames(self, video_path: Path, output_dir: Path, count: int = 5) -> list[Path]:
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
            
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames <= 0:
            cap.release()
            return []
            
        interval = total_frames // (count + 1)
        if interval == 0: interval = 1
        
        frames = []
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for i in range(count):
            frame_idx = (i + 1) * interval
            if frame_idx >= total_frames:
                break
                
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if ret:
                frame_filename = f"frame_{i:03d}.jpg"
                frame_path = output_dir / frame_filename
                cv2.imwrite(str(frame_path), frame)
                frames.append(frame_path)
                
        cap.release()
        return frames
```

- [ ] **Step 2: Run test to verify it passes**

Run: `pytest tests/backend/test_video_process.py -v`
Expected: PASS

### Task 3: Add Edge Case Tests

**Files:**
- Modify: `tests/backend/test_video_process.py`

- [ ] **Step 1: Add test for non-existent video**

```python
def test_extract_key_frames_invalid_path(tmp_path):
    service = VideoService()
    with pytest.raises(ValueError, match="Could not open video file"):
        service.extract_key_frames(Path("non_existent.mp4"), tmp_path)
```

- [ ] **Step 2: Run tests**

Run: `pytest tests/backend/test_video_process.py -v`
Expected: PASS
