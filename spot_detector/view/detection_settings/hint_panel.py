from enum import IntEnum

from PySide6.QtCore import (
    Slot,
)
from PySide6.QtGui import (
    QTextDocument,
)
from PySide6.QtWidgets import (
    QTextBrowser,
    QWidget,
)

from spot_detector import rc_documentation  #  WARN: Do not remove # noqa: F401  # pyright: ignore[reportUnusedImport]


class Hint(IntEnum):
    DEFAULT = 0
    MIN_DIST = 1
    AREA = 2
    CIRC = 3
    CONV = 4

    COLORS = 0

    def as_anchor_id(self) -> str:
        match self:
            # TODO : Add case Hint.COLORS
            # TODO : Add case Hint.MIN_DIST
            case Hint.MIN_DIST:
                return "dist"
            case Hint.AREA:
                return "area"
            case Hint.CIRC:
                return "circ"
            case Hint.CONV:
                return "conv"
            case _:
                return "title"

    @staticmethod
    def hint_count() -> int:
        return 9


class HintPanel(QTextBrowser):
    def __init__(
        self,
        /,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(
            parent,
        )
        self.setSource(
            "qrc:resources/docs/detection_settings_help.html",
            QTextDocument.ResourceType.HtmlResource,
        )

    @Slot(Hint)
    def select_hint(self, id: Hint):
        self.scrollToAnchor(id.as_anchor_id())


if __name__ == "__main__":
    import sys

    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    win = HintPanel()
    win.setMinimumSize(400, 800)
    win.show()
    print(win.document().defaultStyleSheet())
    sys.exit(app.exec())
