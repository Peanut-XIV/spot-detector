import sys

from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QScrollArea,
    QSplitter,
    QWidget,
)

from spot_detector.model.models import ColorAndParams, DetParams
from spot_detector.view.detection_settings.hint_panel import HintPanel
from spot_detector.view.detection_settings.label_categories_widget import (
    LabelCategoriesWidget,
)
from spot_detector.view.detection_settings.settings_fields import SettingsFields


class DetectionSettings(QWidget):
    focused_changed: Signal = Signal(DetParams)
    focused_model_changed: Signal = Signal(DetParams)

    def __init__(
        self,
        model: ColorAndParams,
        parent: QWidget | None = None,
        f: Qt.WindowType = Qt.WindowType.Widget,
    ) -> None:
        super().__init__(parent, f)
        self.selected_color: int = 0
        self.selected_hint: int = 0

        self.model: ColorAndParams = model

        layout = QHBoxLayout(self)
        layout.setObjectName("Detection_settings_layout")
        split = QSplitter(Qt.Orientation.Horizontal, self)
        split.setObjectName("Detection_settings_splitter")

        # Colors
        # TODO: change to a list that can add and remove entries
        self.label_categories: LabelCategoriesWidget = LabelCategoriesWidget(self.model.det_params, split)
        self.label_categories.setObjectName("Detection_settings_color_list")
        split.addWidget(self.label_categories)

        # Fields
        fields_widget = QScrollArea(self)
        fields_widget.setObjectName("Detection_settings_Fields_container")
        self.fields: SettingsFields = SettingsFields(self.model.det_params[0], self)
        self.fields.setObjectName("Detection_settings_Fields")
        self.fields.setMinimumWidth(300)
        self.fields.setMaximumWidth(300)
        fields_widget.setWidget(self.fields)
        fields_widget.setMinimumWidth(300)
        fields_widget.setMaximumWidth(300)
        split.addWidget(fields_widget)

        # Hint
        help_widget = QScrollArea(self)
        help_widget.setObjectName("scroll_area_2")
        help_widget.setMinimumWidth(400)
        self.help_panel: HintPanel = HintPanel(self, help_widget)
        self.help_panel.setMinimumWidth(400)
        help_widget.setWidget(self.help_panel)
        split.addWidget(help_widget)

        layout.addWidget(split)
        self.setLayout(layout)

        _ = self.fields.clicked.connect(self.help_panel.select_hint)
        _ = self.fields.modelChanged.connect(self.label_categories.update_focused_model)
        _ = self.label_categories.focused_category_changed.connect(self.fields.load)
        _ = self.label_categories.model_list_changed.connect(self.handle_models_change)

    def load(self, model: ColorAndParams):
        self.label_categories.update_models.emit(model.det_params)
        self.fields.load(model.det_params[0])

    @Slot(list)
    def handle_models_change(self, models: list[DetParams]):
        # print("updating model")
        self.model.det_params = models


if __name__ == "__main__":
    settings = ColorAndParams.from_defaults("white")
    settings.append_new_color("orang")
    app = QApplication(sys.argv)
    bidule = DetectionSettings(settings)
    bidule.show()
    sys.exit(app.exec())
