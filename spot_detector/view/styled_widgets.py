from PySide6.QtWidgets import QGroupBox, QWidget


class StyledGroupBox(QGroupBox):
    """A QGroupBox with a larger title.

    Uses stylesheet to keep the styling as close to native as possible.
    """
    def __init__(self, title: str | None, parent: QWidget | None = None):
        if title is None:
            super().__init__(parent)
        else:
            super().__init__(title, parent)
        self.setStyleSheet(
            """
            QGroupBox {
                font-size: 14pt;
                font-weight: bold;
            }

            QGroupBox::title {
                text-align: top;
                background: rgba(0,0,0,0);
            }
            """
        )


if __name__ == "__main__":
    import sys

    from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout

    app = QApplication(sys.argv)
    window = StyledGroupBox("My title")
    layout = QVBoxLayout(window)
    label = QLabel("random text", window)
    layout.addWidget(label)
    window.show()

    sys.exit(app.exec())
