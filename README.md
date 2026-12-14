# Her Eyes

A small video-to-ASCII player built with Python, OpenCV, NumPy, and Pygame.

Her Eyes reads a video, detects the visible frame area, converts each frame into
an ASCII character grid, and reveals the grid over a short introduction. The
included demo starts automatically.

## Features

- Automatic cropping of empty or black border regions
- Stable contrast calibrated across the complete video
- Frame-by-frame ASCII rendering
- Animated, repeatable draw-in effect
- Hold-last-frame behavior during dark flashes
- Configurable video path and rendering settings

## Requirements

- Python 3.10 or newer
- A desktop environment capable of opening a Pygame window

## Setup

```bash
git clone https://github.com/sumit2009personal/her-eyes.git
cd her-eyes
python -m venv .venv
```

Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS or Linux, use:

```bash
source .venv/bin/activate
```

Then install the dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run

```bash
python main.py
```

You can choose another video with:

```bash
python main.py --video path/to/video.mp4
```

Press `Esc` or close the window to exit.

## Project structure

```text
Her Eyes/
├── assets/
│   └── her_eyes.mp4
├── src/
│   └── her_eyes/
│       ├── __init__.py
│       ├── app.py
│       ├── config.py
│       └── video.py
├── main.py
├── requirements.txt
└── README.md
```

## Configuration

Rendering defaults are in `src/her_eyes/config.py`. The main settings include
the number of ASCII columns, font size, colors, introduction duration, and
character ramp.

## License

This project is licensed under the [MIT License](LICENSE).

