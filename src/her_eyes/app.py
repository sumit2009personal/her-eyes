import argparse
import sys
from pathlib import Path

import numpy as np
import pygame

from .config import DEFAULT_VIDEO, RenderSettings
from .video import VideoDecoder


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="Her Eyes",
        description="Render a video as a reveal-style ASCII animation.",
    )
    parser.add_argument(
        "--video",
        type=Path,
        default=DEFAULT_VIDEO,
        help="Video file to display.",
    )
    return parser


def run(video_path: str | Path, settings: RenderSettings | None = None) -> None:
    settings = settings or RenderSettings()

    sequence = VideoDecoder(video_path, settings.columns).decode(
        character_count=len(settings.character_ramp),
        hold_dark=settings.hold_during_dark_frames,
    )

    pygame.init()
    try:
        font = pygame.font.SysFont(
            "consolas,menlo,dejavusansmono",
            settings.font_size,
        )
        cell_width = font.size("M")[0]
        cell_height = font.get_linesize()

        window_width = settings.columns * cell_width
        window_height = sequence.row_count * cell_height
        window = pygame.display.set_mode((window_width, window_height))
        pygame.display.set_caption("Her Eyes")

        glyphs = [
            font.render(character, True, settings.ink)
            for character in settings.character_ramp
        ]
        appearance = np.random.default_rng(settings.appearance_seed).random(
            (sequence.row_count, settings.columns)
        )

        clock = pygame.time.Clock()
        started_at = pygame.time.get_ticks()
        active = True

        while active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    active = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    active = False

            elapsed_seconds = (pygame.time.get_ticks() - started_at) / 1000.0
            reveal_progress = min(
                1.0,
                elapsed_seconds / settings.introduction_seconds,
            )
            frame_index = int(elapsed_seconds * sequence.fps) % len(sequence.cells)
            grid = sequence.cells[frame_index]

            window.fill(settings.background)
            for row_index, row in enumerate(grid):
                for column_index, character_index in enumerate(row):
                    if (
                        character_index
                        and appearance[row_index, column_index] <= reveal_progress
                    ):
                        window.blit(
                            glyphs[character_index],
                            (column_index * cell_width, row_index * cell_height),
                        )

            pygame.display.flip()
            clock.tick(sequence.fps)
    finally:
        pygame.quit()


def entrypoint() -> None:
    args = build_parser().parse_args()
    try:
        run(args.video)
    except (FileNotFoundError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
