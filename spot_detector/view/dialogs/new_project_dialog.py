from pydantic import ValidationError
from PySide6.QtCore import (
    Qt,
    Slot,
)
from PySide6.QtWidgets import (
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from spot_detector.model.project import Project
from spot_detector.view.welcome_window_interface import WelcomeWindowInterface


class NewProjectDialog(QDialog):
    def __init__(
        self,
        parent: QWidget | None = None,
        f: Qt.WindowType = Qt.WindowType.Dialog,
    ) -> None:
        super().__init__(parent, f)

        self.cancel_button: QPushButton
        self.create_button: QPushButton
        self.name_line: QLineEdit

        self.setWindowTitle("New project creation")

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Fill in the fields to create a new project:", self))

        left_panel = self._create_left_panel()
        layout.addWidget(left_panel)

        layout.addStretch(1)

        layout_btm = QHBoxLayout()
        self.cancel_button = QPushButton("Cancel", self)
        layout_btm.addWidget(self.cancel_button)

        layout_btm.addStretch(1)

        self.create_button = QPushButton("Create", self)
        self.create_button.setDefault(True)
        layout_btm.addWidget(self.create_button)
        layout.addLayout(layout_btm)

        _ = self.create_button.clicked.connect(self.attempt_create)
        _ = self.cancel_button.clicked.connect(self.reject)

    def _create_left_panel(self):
        panel = QWidget(self)
        panel.setMinimumWidth(600)

        layout = QGridLayout(panel)
        l0 = QLabel("Name:", self)
        layout.addWidget(l0, 0, 0)
        _ = layout.setAlignment(l0, Qt.AlignmentFlag.AlignRight)
        self.name_line = QLineEdit("Unnamed_project", self)
        layout.addWidget(self.name_line, 0, 1)

        panel.setLayout(layout)
        return panel

    @Slot()
    def attempt_create(self):
        data = {"name": self.name_line.text()}
        output = None
        error_text = "data is None"

        validation_success = True
        try:
            output = Project.from_dict(data)
        except ValidationError as e:
            # Error message
            validation_success = False
            error_text = str(e)

        if validation_success:
            parent = self.parent()
            if isinstance(parent, WelcomeWindowInterface) and output is not None:
                parent.setProject(output)
                self.accept()
            else:
                message = QMessageBox(self)
                message.setText("Error: Parent of NewProjectDialog is not supported")
                _ = message.exec()

        elif not validation_success or output is None:
            message = QMessageBox(self)
            message.setText("Error: the input data may not be valid:\n" + error_text)
            _ = message.exec()
            # raise validation error message
            # don't close dialog


if __name__ == "__main__":

    import sys

    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    truc = NewProjectDialog(None)
    truc.show()
    sys.exit(app.exec())
