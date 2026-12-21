"""
PNG sprite yükleyici.

Sprite'lar `assets/sprites/` altındaki şeffaf PNG'lerden yüklenir
(sahibinin calico kedisinden çıkarıldı). Hepsi aynı kaynaktan geldiği
için TEK bir ölçek faktörüyle büyütülür/küçültülür; böylece pozlar
arası boyut oranı korunur (uyuyan kedi küçük, gerinen kedi uzun kalır).

Her poz için hem sağa (_r) hem sola (_l, aynalanmış) bakan sürüm üretilir.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap

SPRITE_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"

# Ekrandaki "oturan kedi" yüksekliği (piksel). Diğer tüm pozlar buna
# göre aynı oranla ölçeklenir.
TARGET_SIT_HEIGHT = 150

# Mevcut poz dosyaları (dosya adları, uzantısız)
POSES = ["sit", "walk_a", "walk_b", "pounce", "loaf", "sleep", "stretch", "play"]


def load_sprites(target_height: int = TARGET_SIT_HEIGHT) -> dict[str, QPixmap]:
    """
    Tüm pozları yükler, 'sit' yüksekliğini hedef yüksekliğe getiren tek bir
    ölçekle büyütür/küçültür ve {poz}_r / {poz}_l anahtarlarıyla döndürür.
    """
    raw: dict[str, QImage] = {}
    for name in POSES:
        path = SPRITE_DIR / f"{name}.png"
        img = QImage(str(path))
        if img.isNull():
            raise FileNotFoundError(f"Sprite yüklenemedi: {path}")
        raw[name] = img

    base_h = raw["sit"].height()
    factor = target_height / base_h

    sprites: dict[str, QPixmap] = {}
    for name, img in raw.items():
        w = max(1, round(img.width() * factor))
        h = max(1, round(img.height() * factor))
        scaled = img.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        sprites[name + "_r"] = QPixmap.fromImage(scaled)
        sprites[name + "_l"] = QPixmap.fromImage(scaled.mirrored(True, False))
    return sprites


def max_size(sprites: dict[str, QPixmap]) -> tuple[int, int]:
    """Tüm sprite'lar arasındaki en büyük (genişlik, yükseklik)."""
    w = max(p.width() for p in sprites.values())
    h = max(p.height() for p in sprites.values())
    return w, h
