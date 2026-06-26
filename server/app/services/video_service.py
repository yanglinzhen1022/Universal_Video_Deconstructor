import cv2
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class VideoService:
    def extract_key_frames(self, video_path: Path, output_dir: Path, count: int = 5) -> list[Path]:
        if count <= 0:
            return []
            
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
            
        try:
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if total_frames <= 0:
                return []
                
            interval = max(1, total_frames // (count + 1))
            frames = []
            output_dir.mkdir(parents=True, exist_ok=True)
            
            for i in range(count):
                frame_idx = (i + 1) * interval
                if frame_idx >= total_frames:
                    break
                    
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if ret:
                    frame_path = output_dir / f"frame_{i:03d}.jpg"
                    if cv2.imwrite(str(frame_path), frame):
                        frames.append(frame_path)
                    else:
                        logger.error(f"Failed to write frame to {frame_path}")
            return frames
        finally:
            cap.release()
