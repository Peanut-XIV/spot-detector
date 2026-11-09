import sys
from typing import Self, TypeGuard, override

from PySide6.QtCore import Qt, Signal, SignalInstance, Slot
from PySide6.QtGui import QColor, QIcon, QKeyEvent
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from spot_detector import rc_icons  # WARN: Do not remove  # pyright: ignore[reportUnusedImport] # noqa: F401
from spot_detector.model.models import DetParams
from spot_detector.view.base_list_widget import MoveListWidget


class LabelCategoryItem(QListWidgetItem):
    def __init__(
        self,
        index: int,
        model: DetParams,
        focused: bool = False,
        listview: QListWidget | None = None,
    ):
        name_str = f"{index + 1} - {model.color_name}"
        super().__init__(name_str, listview)
        self.checked_icon: QIcon = QIcon(":resources/icons/select_icon/select_on_64.png")
        self.unchecked_icon: QIcon = QIcon(":resources/icons/select_icon/select_off_64.png")

        self.set_focused_state(focused)

        self.index: int = index
        self.model: DetParams = model.model_copy(deep=True)
        self.update_text()

    @Slot()
    def update_text(self):
        name_str = f"{self.index + 1} - {self.model.color_name}"
        self.setText(name_str)

    @Slot(bool)
    def set_focused_state(self, focused: bool):
        base_brush = self.listWidget().palette().base()
        if focused:
            self.setIcon(self.checked_icon)
            base_color = base_brush.color()
            new_color = blend_colors(QColor("green"), base_color)
            self.setBackground(new_color)
        else:
            self.setIcon(self.unchecked_icon)
            self.setBackground(base_brush)

    def set_index(self, index: int):
        self.index = index
        self.update_text()

    @classmethod
    def is_item(cls, item: QListWidgetItem) -> TypeGuard[Self]:
        return isinstance(item, cls)


def blend_colors(c1: QColor, c2: QColor, blend_ratio: float = 0.5) -> QColor:
    blend_ratio = max(0.0, min(1.0, blend_ratio))
    r1, g1, b1 = c1.red(), c1.green(), c1.blue()
    r2, g2, b2 = c2.red(), c2.green(), c2.blue()
    r3 = int(r1 * blend_ratio + r2 * (1 - blend_ratio))
    g3 = int(g1 * blend_ratio + g2 * (1 - blend_ratio))
    b3 = int(b1 * blend_ratio + b2 * (1 - blend_ratio))
    return QColor.fromRgb(r3, g3, b3)



class LabelCategoryListWidget(MoveListWidget):
    model_list_changed: Signal = Signal(list, name="list_widget_model_has_changed")
    focused_category_changed: Signal = Signal(DetParams)
    update_names: Signal = Signal()

    def __init__(
        self,
        model: list[DetParams],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self.focused_item: LabelCategoryItem

        self.set_list(model)
        # self.focused_item is guaranteed to exist by that point
        # if model is empty, raises ValueError

        _ = self.itemDoubleClicked.connect(self.onItemDoubleClicked)

    @override
    def keyPressEvent(self, event: QKeyEvent) -> None:
        key = event.key()
        if key == Qt.Key.Key_Up:
            self.move_sel_up_action.trigger()
        elif key == Qt.Key.Key_Down:
            # call action move down
            self.move_sel_down_action.trigger()

    def set_list(self, entries: list[DetParams]):
        """Clears the current list and load the new entries into the list

        Does not accept an empty list.
        """
        if len(entries) == 0:
            raise ValueError("At least one entry must be provided")

        self.clear()

        for i, model in enumerate(entries):
            if i == 0:
                item = LabelCategoryItem(i, model, True, self)
                self.focused_item = item
            else:
                item = LabelCategoryItem(i, model, False, self)
            _ = self.update_names.connect(item.update_text)

        self.show()
        self.send_focused()

    def send_focused(self):
        # print(f"Category list: [TX] sending newly focused category settings model {self.focused_item.model.color_name}")
        self.focused_category_changed.emit(self.focused_item.model.model_copy(deep=True))

    def send_new_models(self):
        content = self.get_list()
        self.model_list_changed.emit(content)

    @property
    def focused_item_index(self) -> int:
        return self.indexFromItem(self.focused_item).row()

    def get_list(self) -> list[DetParams]:
        output = []
        items = [self.item(i) for i in range(self.count())]
        valid_items = filter(LabelCategoryItem.is_item, items)
        output = [item.model.model_copy(deep=True) for item in valid_items]
        return output

    def _get_items(self) -> list[LabelCategoryItem]:
        items = [self.item(row) for row in range(self.count())]
        items = filter(LabelCategoryItem.is_item, items)
        return list(items)

    def set_focused_item(self, item: QListWidgetItem):
        prev_focused = self.focused_item
        if prev_focused is item:
            return

        if not LabelCategoryItem.is_item(item):
            return

        prev_focused.set_focused_state(False)
        item.set_focused_state(True)
        self.focused_item = item
        self.send_focused()

    @Slot(DetParams)
    def update_focused_model(self, model: DetParams):
        # print(f"Category list: [RX] updated model {model.color_name}")
        self.focused_item.model = model
        self.update_focused_item_name()
        self.send_new_models()

    @Slot()
    def reindex_items(self):
        for item in self._get_items():
            idx = self.indexFromItem(item).row()
            item.set_index(idx)

    @Slot()
    @override
    def move_sel_up(self):
        super().move_sel_up()
        self.reindex_items()

    @Slot()
    @override
    def move_sel_down(self):
        super().move_sel_down()
        self.reindex_items()

    @Slot(QListWidgetItem)
    def onItemDoubleClicked(self, item: QListWidgetItem):
        if not LabelCategoryItem.is_item(item):
            # print("item is not of class LabelListItem")
            return
        self.set_focused_item(item)

    @Slot()
    def insert_new_after_focused_item(self):
        next_idx = self.focused_item_index + 1
        model = DetParams.from_prepopulated_defaults(next_idx + 1)
        model.color_name = "new color"
        item = LabelCategoryItem(next_idx, model, False, None)
        self.insertItem(next_idx, item)
        self.reindex_items()
        self.send_new_models()

    @Slot()
    def add_new_item(self):
        idx = self.count()
        model = DetParams.from_prepopulated_defaults(idx + 1)
        _ = LabelCategoryItem(idx, model, False, self)
        self.reindex_items()
        self.send_new_models()

    @Slot()
    def duplicate_focused_item(self):
        item = self.focused_item
        model = item.model.model_copy(deep=True)
        model.color_name = model.color_name + "(copy)"
        next_idx = self.focused_item_index + 1
        item = LabelCategoryItem(next_idx, model, False, None)
        self.insertItem(next_idx, item)
        self.reindex_items()
        self.send_new_models()

    @Slot()
    def delete_focused_item(self):
        items = self._get_items()
        if len(items) <= 1:
            # TODO: Send audio feedback that it is impossible?
            return
        idx = self.focused_item_index
        _ = self.takeItem(idx)
        if idx == self.count():
            idx -= 1
        self.reindex_items()

        new_focus = self.item(idx)
        if LabelCategoryItem.is_item(new_focus):
            self.focused_item = new_focus
            new_focus.set_focused_state(True)
            self.send_focused()
            self.send_new_models()
            return

        items = self._get_items()
        new_focus = items[0]

        new_focus.set_focused_state(True)
        self.focused_item = new_focus
        self.send_focused()
        self.send_new_models()

    @Slot()
    def update_focused_item_name(self):
        self.focused_item.update_text()


class LabelCategoriesWidget(QWidget):
    update_models: Signal = Signal(list)
    update_focused_model: Signal = Signal(DetParams)

    def __init__(
        self,
        model: list[DetParams],
        parent: QWidget | None = None,
        f: Qt.WindowType = Qt.WindowType.Widget,
    ) -> None:
        super().__init__(parent, f)

        l1 = QVBoxLayout(self)

        self.list: LabelCategoryListWidget = LabelCategoryListWidget(model, parent)
        _ = self.update_focused_model.connect(self.list.update_focused_model)
        _ = self.update_models.connect(self.list.set_list)
        l1.addWidget(self.list)

        l2 = QHBoxLayout()
        # TODO: create actions beforehand with attributed names, hover, icons...
        self.remove_button: QPushButton = QPushButton("Remove", self)
        self.remove_button.setDefault(False)
        self.add_button: QPushButton = QPushButton("Add", self)
        self.add_button.setDefault(False)
        l2.addWidget(self.remove_button)
        l2.addWidget(self.add_button)
        l2.addStretch()

        self.duplicate_button: QPushButton = QPushButton("Duplicate", self)
        self.duplicate_button.setDefault(False)
        self.insert_button: QPushButton = QPushButton("Insert", self)
        self.insert_button.setDefault(False)
        l2.addWidget(self.duplicate_button)
        l2.addWidget(self.insert_button)
        l1.addLayout(l2)

        _ = self.remove_button.clicked.connect(self.list.delete_focused_item)
        _ = self.add_button.clicked.connect(self.list.add_new_item)
        _ = self.duplicate_button.clicked.connect(self.list.duplicate_focused_item)
        _ = self.insert_button.clicked.connect(self.list.insert_new_after_focused_item)

        self.setLayout(l1)

    @property
    def model_list_changed(self) -> SignalInstance:
        return self.list.model_list_changed

    @property
    def focused_category_changed(self) -> SignalInstance:
        return self.list.focused_category_changed


if __name__ == "__main__":
    model: list[DetParams] = []

    for i in range(10):
        model.append(DetParams.from_prepopulated_defaults(i + 1))

    app = QApplication(sys.argv)
    win = LabelCategoriesWidget(model)
    win.show()
    sys.exit(app.exec())
