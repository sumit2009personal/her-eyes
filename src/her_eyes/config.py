from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_VIDEO = PROJECT_ROOT / "assets" / "her_eyes.mp4"


@dataclass(frozen=True)
class RenderSettings:
    columns: int = 110
    font_size: int = 11
    background: tuple[int, int, int] = (5, 5, 20)
    ink: tuple[int, int, int] = (240, 220, 205)
    introduction_seconds: float = 5.0
    character_ramp: str = " .:-=+*#%@"
    hold_during_dark_frames: bool = True
    appearance_seed: int = 7

