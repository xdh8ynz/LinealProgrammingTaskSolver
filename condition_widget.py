from PySide6.QtGui import QRegularExpressionValidator, QFont, Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QTableView, QPushButton, \
    QHeaderView, QFrame

from function_model import FunctionModel
from limits_model import LimitsModel


class ConditionWidget(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        font_task_title = QFont()
        font_task_title.setBold(True)

        layout_function = QVBoxLayout()
        main_layout.addLayout(layout_function)
        label_function = QLabel("Целевая функция")
        label_function.setFont(font_task_title)
        layout_function.addWidget(label_function)
        layout_function.addSpacing(25)
        function_view = QTableView()
        function_view.setContentsMargins(0, 0, 0, 0)
        function_view.setFixedHeight(50)
        layout_function.addWidget(function_view)
        function_view.setFrameShape(QFrame.Shape.NoFrame)
        function_model = FunctionModel()
        function_view.setModel(function_model)
        layout_function.setContentsMargins(0, 0, 0, 0)

        main_layout.addSpacing(30)

        layout_limits = QVBoxLayout()
        layout_limits.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        main_layout.addLayout(layout_limits)
        label_limits = QLabel("Ограничения")
        label_limits.setFont(font_task_title)
        layout_limits.addWidget(label_limits)
        layout_limits.addSpacing(25)
        limits_view = QTableView()
        layout_limits.addWidget(limits_view)
        limits_view.setFrameShape(QFrame.Shape.NoFrame)
        limits_view.setContentsMargins(0, 0, 0, 0)
        limits_model = LimitsModel()
        limits_view.setModel(limits_model)
        layout_limits.setContentsMargins(0, 0, 0, 0)

        main_layout.addStretch()
