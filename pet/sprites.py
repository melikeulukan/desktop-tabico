"""Sprite and animation loader.

Static poses live in assets/sprites/*.png.
Animations live in assets/sprites/anim/<name>/<i>.png as aligned frames.
Everything is scaled by one factor derived from the sit pose, so sizes stay
consistent. Each image gets a right 'r' and a mirrored left 'l' variant.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap

SPRITE_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"
ANIM_DIR = SPRITE_DIR / "anim"

# On screen height of the sitting cat in pixels. Everything scales to this.
TARGET_SIT_HEIGHT = 75

# Static poses used for the ACTION state and as fallback
STATIC_POSES = ["sit", "pounce", "loaf", "stretch"]

# Animations and their frame counts
ANIMATIONS = {"walk": 6, "idle": 3, "sleep": 2, "blink": 2, "play": 4}

Pair = dict  # {"r": QPixmap, "l": QPixmap}


def _load(path: Path) -> QImage:
    img = QImage(str(path))
    if img.isNull():
        raise FileNotFoundError(f"Image not found: {path}")
    return img


def _scaled_pair(img: QImage, factor: float) -> Pair:
    w = max(1, round(img.width() * factor))
    h = max(1, round(img.height() * factor))
    s = img.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    return {"r": QPixmap.fromImage(s), "l": QPixmap.fromImage(s.mirrored(True, False))}


def load_all(target_height: int = TARGET_SIT_HEIGHT):
    """Return statics and anims.

    statics: {pose: {"r","l"}}
    anims:   {name: [ {"r","l"}, ... ]}
    """
    sit = _load(SPRITE_DIR / "sit.png")
    factor = target_height / sit.height()

    statics: dict[str, Pair] = {
        name: _scaled_pair(_load(SPRITE_DIR / f"{name}.png"), factor)
        for name in STATIC_POSES
    }

    anims: dict[str, list[Pair]] = {}
    for name, count in ANIMATIONS.items():
        anims[name] = [
            _scaled_pair(_load(ANIM_DIR / name / f"{i}.png"), factor)
            for i in range(count)
        ]
    return statics, anims


def max_size(statics: dict[str, Pair], anims: dict[str, list[Pair]]) -> tuple[int, int]:
    """Largest width and height across all frames."""
    pixes = [d["r"] for d in statics.values()]
    for frames in anims.values():
        pixes += [d["r"] for d in frames]
    return max(p.width() for p in pixes), max(p.height() for p in pixes)
