"""Winter themed desktop pet. Run with: python main.py

Works on Windows and Ubuntu.
"""

import sys

from PySide6.QtWidgets import QApplication

from pet.pet_widget import PetWidget


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)

    pet = PetWidget()
    pet.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
