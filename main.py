"""
Kış temalı masaüstü evcil hayvan (desktop pet).

Çalıştırma:
    python main.py

Windows ve Ubuntu (X11/Wayland) üzerinde çalışır.
"""

import sys

from PySide6.QtWidgets import QApplication

from pet.pet_widget import PetWidget


def main() -> int:
    app = QApplication(sys.argv)
    # Son pencere kapansa bile menüden "Çıkış" ile kapatılana dek yaşasın.
    app.setQuitOnLastWindowClosed(True)

    pet = PetWidget()
    pet.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
