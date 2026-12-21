"""
Masaüstü evcil hayvan penceresi.

- Çerçevesiz, şeffaf, her zaman üstte duran küçük bir pencere.
- Kedi ekranın altında gezinir, durur, bazen uyur.
- Sol tıkla sürüklenebilir, sağ tıkla menü (uyku/kar/çıkış) açılır.
- Kış teması: kışlık atkı + pencere içinde yağan kar + uyurken 'z z z'.

Çapraz platform notu:
  Windows ve Ubuntu/X11'de sorunsuz. Ubuntu/Wayland'de "her zaman üstte"
  ve kesin konumlandırma pencere yöneticisine göre kısıtlı olabilir.
"""

from __future__ import annotations

import random

from PySide6.QtCore import Qt, QTimer, QPoint, QRectF
from PySide6.QtGui import QPainter, QColor, QFont, QAction
from PySide6.QtWidgets import QWidget, QApplication, QMenu

from . import sprites


# Durumlar
IDLE = "idle"
WALK = "walk"
SLEEP = "sleep"
ACTION = "action"   # kısa süreli hareket (pounce/stretch/play)
DRAG = "drag"

FPS = 20                        # saniyedeki kare
TICK_MS = int(1000 / FPS)
WALK_SPEED = 4                  # tick başına yatay piksel

# "Oyun" durumunda gösterilecek ekstra pozlar
ACTION_POSES = ["pounce", "stretch", "play"]


class Snowflake:
    """Pencere içinde yağan tek bir kar tanesi."""

    __slots__ = ("x", "y", "speed", "size", "drift", "phase")

    def __init__(self, w: int, h: int):
        self.reset(w, h, initial=True)

    def reset(self, w: int, h: int, initial: bool = False):
        self.x = random.uniform(0, w)
        self.y = random.uniform(-h, 0) if not initial else random.uniform(0, h)
        self.speed = random.uniform(0.6, 1.8)
        self.size = random.choice([2, 2, 3])
        self.drift = random.uniform(-0.4, 0.4)
        self.phase = random.uniform(0, 6.28)

    def step(self, w: int, h: int):
        self.phase += 0.08
        self.x += self.drift + 0.3 * (random.random() - 0.5)
        self.y += self.speed
        if self.y > h:
            self.reset(w, h)


class PetWidget(QWidget):
    def __init__(self):
        super().__init__()

        # --- Pencere ayarları (çerçevesiz / şeffaf / üstte) ---
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool  # görev çubuğunda görünmesin
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setWindowTitle("Kış Kedisi")

        # --- Sprite'ları PNG'lerden yükle (her poz için sağ/sol) ---
        self._sprites = sprites.load_sprites()
        sw, sh = sprites.max_size(self._sprites)
        self._sprite_w, self._sprite_h = sw, sh

        # Pencere, en büyük sprite'tan biraz büyük: üstte kar + uyurken 'z' için yer.
        self._w = self._sprite_w + 40
        self._h = self._sprite_h + 60
        self.resize(self._w, self._h)

        # Mevcut aksiyon pozu (ACTION durumunda seçilir)
        self._action_pose = "play"

        # --- Kar taneleri ---
        self._snow_on = True
        self._snow = [Snowflake(self._w, self._h) for _ in range(22)]

        # --- Durum makinesi ---
        self._state = IDLE
        self._facing = "r"            # 'r' sağ, 'l' sol
        self._tick = 0
        self._state_ticks = 0         # mevcut durumda geçen tick
        self._state_duration = self._rand_idle_ticks()
        self._target_x = None
        self._bob = 0                 # dikey zıplama ofseti
        self._z_phase = 0.0

        # --- Sürükleme ---
        self._dragging = False
        self._drag_offset = QPoint()

        # --- Başlangıç konumu: ekranın altı ---
        self._place_on_screen()

        # --- Animasyon zamanlayıcısı ---
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_tick)
        self._timer.start(TICK_MS)

    # ------------------------------------------------------------------ setup
    def _place_on_screen(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self._screen = screen
        x = random.randint(screen.left(), max(screen.left(), screen.right() - self._w))
        y = screen.bottom() - self._h + 10
        self.move(x, y)

    @staticmethod
    def _rand_idle_ticks() -> int:
        return random.randint(FPS * 2, FPS * 5)

    # ------------------------------------------------------------- state loop
    def _update_tick(self):
        self._tick += 1
        self._state_ticks += 1

        # Kar her durumda yağsın
        if self._snow_on:
            for f in self._snow:
                f.step(self._w, self._h)

        if self._state == IDLE:
            self._update_idle()
        elif self._state == WALK:
            self._update_walk()
        elif self._state == SLEEP:
            self._update_sleep()
        elif self._state == ACTION:
            self._update_action()
        # DRAG: kullanıcı kontrolünde, sadece çiz

        self.update()  # yeniden çizim tetikle

    def _update_idle(self):
        # Hafif nefes/zıplama
        self._bob = 1 if (self._tick % 20 >= 10) else 0

        if self._state_ticks >= self._state_duration:
            # Sıradaki davranış: çoğunlukla yürü, bazen oyna, ara sıra uyu
            r = random.random()
            if r < 0.15:
                self._enter_sleep()
            elif r < 0.40:
                self._enter_action()
            else:
                self._enter_walk()

    def _update_walk(self):
        if self._target_x is None:
            self._enter_idle()
            return
        x = self.x()
        if abs(x - self._target_x) <= WALK_SPEED:
            self.move(self._target_x, self.y())
            self._enter_idle()
            return
        step = WALK_SPEED if self._target_x > x else -WALK_SPEED
        self._facing = "r" if step > 0 else "l"
        self.move(x + step, self.y())
        self._bob = 1 if (self._tick % 6 < 3) else 0

    def _update_sleep(self):
        self._z_phase += 0.05
        if self._state_ticks >= self._state_duration:
            self._enter_idle()

    def _update_action(self):
        # Küçük bir canlılık için hafif zıplama
        self._bob = 1 if (self._tick % 8 >= 4) else 0
        if self._state_ticks >= self._state_duration:
            self._enter_idle()

    # ----------------------------------------------------------- transitions
    def _enter_idle(self):
        self._state = IDLE
        self._state_ticks = 0
        self._state_duration = self._rand_idle_ticks()
        self._bob = 0

    def _enter_walk(self):
        self._state = WALK
        self._state_ticks = 0
        left = self._screen.left()
        right = max(left, self._screen.right() - self._w)
        self._target_x = random.randint(left, right)

    def _enter_sleep(self):
        self._state = SLEEP
        self._state_ticks = 0
        self._state_duration = random.randint(FPS * 4, FPS * 9)
        self._z_phase = 0.0

    def _enter_action(self):
        self._state = ACTION
        self._state_ticks = 0
        self._state_duration = random.randint(int(FPS * 1.2), FPS * 2)
        self._action_pose = random.choice(ACTION_POSES)

    # -------------------------------------------------------------- painting
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, False)

        # Kedi sprite'ı seç
        pix = self._current_pixmap()

        # Yatay ortala, dikeyde alta yasla (+ zıplama ofseti)
        sx = (self._w - pix.width()) // 2
        sy = self._h - pix.height() - 6 - self._bob

        # Kar (kedinin arkasında)
        if self._snow_on:
            self._paint_snow(p)

        p.drawPixmap(sx, sy, pix)

        # Uyurken yükselen 'z z z'
        if self._state == SLEEP:
            self._paint_zzz(p, sx + pix.width() - 10, sy)

        p.end()

    def _current_pixmap(self):
        f = self._facing
        if self._state == SLEEP:
            return self._sprites["sleep_" + f]
        if self._state == WALK:
            # iki kareli yürüme döngüsü
            key = "walk_a_" + f if (self._tick % 10 < 5) else "walk_b_" + f
            return self._sprites[key]
        if self._state == ACTION:
            return self._sprites[self._action_pose + "_" + f]
        # IDLE / DRAG -> oturan poz
        return self._sprites["sit_" + f]

    def _paint_snow(self, p: QPainter):
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 230))
        for fl in self._snow:
            p.drawEllipse(QRectF(fl.x, fl.y, fl.size, fl.size))

    def _paint_zzz(self, p: QPainter, x: int, y: int):
        import math
        p.setPen(QColor(120, 140, 200, 230))
        font = QFont("Arial", 12, QFont.Bold)
        for i in range(3):
            fade = 230 - i * 50
            p.setPen(QColor(120, 140, 200, max(60, fade)))
            font.setPointSize(10 + i * 3)
            p.setFont(font)
            off = math.sin(self._z_phase + i) * 3
            p.drawText(int(x + i * 10 + off), int(y - i * 16), "z")

    # ----------------------------------------------------------- interaction
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._drag_offset = event.globalPosition().toPoint() - self.pos()
            if self._state == SLEEP:
                self._enter_idle()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._dragging:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._dragging:
            self._dragging = False
            # Bırakıldığında tekrar dolaşmaya başla
            self._enter_idle()
            event.accept()

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        act_sleep = QAction("Uyut / Uyandır", self)
        act_sleep.triggered.connect(self._toggle_sleep)
        menu.addAction(act_sleep)

        act_snow = QAction(("Karı kapat" if self._snow_on else "Karı aç"), self)
        act_snow.triggered.connect(self._toggle_snow)
        menu.addAction(act_snow)

        menu.addSeparator()
        act_quit = QAction("Çıkış", self)
        act_quit.triggered.connect(QApplication.quit)
        menu.addAction(act_quit)

        menu.exec(event.globalPos())

    def _toggle_sleep(self):
        if self._state == SLEEP:
            self._enter_idle()
        else:
            self._enter_sleep()

    def _toggle_snow(self):
        self._snow_on = not self._snow_on
