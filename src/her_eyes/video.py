from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


@dataclass
class FrameSequence:
    cells: list[list[list[int]]]
    fps: float

    @property
    def row_count(self) -> int:
        return len(self.cells[0]) if self.cells else 0


class VideoDecoder:
    def __init__(self, path: str | Path, columns: int) -> None:
        self.path = Path(path)
        self.columns = columns

    def decode(self, character_count: int, hold_dark: bool) -> FrameSequence:
        if not self.path.is_file():
            raise FileNotFoundError(f"Video not found: {self.path}")

        bounds = self._find_visible_bounds()
        top, bottom, left, right = bounds

        capture = cv2.VideoCapture(str(self.path))
        if not capture.isOpened():
            raise RuntimeError(f"Could not open video: {self.path}")

        fps = capture.get(cv2.CAP_PROP_FPS)
        if not fps or fps <= 0:
            fps = 30.0

        source_height = max(1, bottom - top)
        source_width = max(1, right - left)
        row_count = max(1, round(self.columns * source_height / source_width * 0.5))

        grayscale_frames: list[np.ndarray] = []
        average_brightness: list[float] = []

        while True:
            available, frame = capture.read()
            if not available:
                break

            visible = frame[top:bottom, left:right]
            if visible.size == 0:
                continue

            gray = cv2.cvtColor(visible, cv2.COLOR_BGR2GRAY)
            average_brightness.append(float(gray.mean()))
            small = cv2.resize(
                gray,
                (self.columns, row_count),
                interpolation=cv2.INTER_AREA,
            )
            grayscale_frames.append(small.astype(np.float32))

        capture.release()

        if not grayscale_frames:
            raise RuntimeError("The video contains no readable frames.")

        brightness = np.asarray(average_brightness)
        dark_threshold = float(np.median(brightness) * 0.4)
        dark_frames = brightness < dark_threshold

        usable = np.stack(
            [
                frame
                for frame, is_dark in zip(grayscale_frames, dark_frames)
                if not is_dark
            ],
            axis=0,
        )
        low, high = np.percentile(usable, (2, 98))
        contrast_range = max(float(high - low), 1.0)

        encoded: list[list[list[int]]] = []
        previous: list[list[int]] | None = None

        for frame, is_dark in zip(grayscale_frames, dark_frames):
            if hold_dark and is_dark and previous is not None:
                encoded.append(previous)
                continue

            normalized = np.clip((frame - low) / contrast_range, 0.0, 1.0)
            indices = (normalized * (character_count - 1)).astype(np.uint8)
            previous = indices.tolist()
            encoded.append(previous)

        return FrameSequence(cells=encoded, fps=fps)

    def _find_visible_bounds(self) -> tuple[int, int, int, int]:
        capture = cv2.VideoCapture(str(self.path))
        frame_width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        frame_height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

        top = frame_height
        left = frame_width
        bottom = 0
        right = 0
        frame_number = 0

        while True:
            available, frame = capture.read()
            if not available:
                break

            if frame_number % 20 == 0:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                active_y, active_x = np.where(gray > 12)
                if active_y.size:
                    top = min(top, int(active_y.min()))
                    bottom = max(bottom, int(active_y.max()) + 1)
                    left = min(left, int(active_x.min()))
                    right = max(right, int(active_x.max()) + 1)
            frame_number += 1

        capture.release()

        if not top < bottom or not left < right:
            return 0, frame_height, 0, frame_width
        return top, bottom, left, right

