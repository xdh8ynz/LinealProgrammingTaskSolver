from PySide6.QtGui import QRegularExpressionValidator, QFont, Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QTableView, QPushButton, \
    QHeaderView, QFrame

from condition_widget import ConditionWidget
from function_model import FunctionModel
from limits_model import LimitsModel
from task_parameters import TaskParameters


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(900, 600)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        task_layout = QHBoxLayout()
        condition_widget = ConditionWidget()
        task_layout.addWidget(condition_widget)
        task_layout.setSpacing(0)
        task_parameters = TaskParameters()
        task_layout.addWidget(task_parameters)
        main_layout.addLayout(task_layout)

        line_buttons_layout = QHBoxLayout()
        main_layout.addLayout(line_buttons_layout)
        button_clear = QPushButton("Очистить")
        line_buttons_layout.addWidget(button_clear)
        button_solve = QPushButton("Решить")
        line_buttons_layout.addWidget(button_solve)
