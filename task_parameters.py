from PySide6.QtCore import Signal
from PySide6.QtGui import QRegularExpressionValidator, Qt, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QHBoxLayout, QLineEdit


class TaskParameters(QWidget):
    count_variables_changed = Signal(int)
    count_limits_changed = Signal(int)

    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)
        main_layout.addSpacing(25)

        font_task_title = QFont()
        font_task_title.setBold(True)

        title = QLabel("Параметры")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setFont(font_task_title)
        main_layout.addWidget(title)
        main_layout.addSpacing(30)

        validator_dimension = QRegularExpressionValidator("[1-9]|1[0-6]")

        layout_count_variable = QHBoxLayout()
        main_layout.addLayout(layout_count_variable)
        label_count_variable = QLabel("Количество переменных: ")
        layout_count_variable.addWidget(label_count_variable)
        self.input_line_count_variable = QLineEdit("3")
        self.input_line_count_variable.setMaxLength(2)
        self.input_line_count_variable.setValidator(validator_dimension)
        self.input_line_count_variable.textChanged.connect(lambda number: self.on_count_variables_change(number))
        self.input_line_count_variable.setFixedWidth(50)
        layout_count_variable.addWidget(self.input_line_count_variable)
        layout_count_variable.addStretch()

        main_layout.addSpacing(10)

        layout_count_limits = QHBoxLayout()
        main_layout.addLayout(layout_count_limits)
        label_count_limits = QLabel("Количество ограничений: ")
        layout_count_limits.addWidget(label_count_limits)
        self.input_line_count_limits = QLineEdit("3")
        self.input_line_count_limits.setMaxLength(2)
        self.input_line_count_limits.setValidator(validator_dimension)
        self.input_line_count_limits.textChanged.connect(lambda number: self.on_count_limits_change(number))
        self.input_line_count_limits.setFixedWidth(50)
        layout_count_limits.addWidget(self.input_line_count_limits)
        layout_count_limits.addStretch()

        main_layout.addSpacing(10)

        method_solve_layout = QVBoxLayout()
        label_choose_method = QLabel("Метод решения")
        method_solve_layout.addWidget(label_choose_method)
        self.method_solve_box = QComboBox()
        self.method_solve_box.addItems(["Метод искусственного базиса", "Базовый симплекс метод"])
        self.method_solve_box.setFixedWidth(350)
        method_solve_layout.addWidget(self.method_solve_box)
        main_layout.addLayout(method_solve_layout)

        main_layout.addSpacing(10)

        problem_optimization_layout = QVBoxLayout()
        label_problem_optimization = QLabel("Задача оптимизации")
        problem_optimization_layout.addWidget(label_problem_optimization)
        self.problem_optimization_box = QComboBox()
        self.problem_optimization_box.addItems(["Минимизировать", "Максимизировать"])
        self.problem_optimization_box.setFixedWidth(350)
        problem_optimization_layout.addWidget(self.problem_optimization_box)
        main_layout.addLayout(problem_optimization_layout)
        problem_optimization_layout.addStretch()

        main_layout.addStretch()

    def on_count_variables_change(self, count_variables):
        try:
            self.count_variables_changed.emit(int(count_variables))
        except ValueError as error:
            print(f"Не удалось преобразовать к дроби значение: {error}")

    def on_count_limits_change(self, count_limits):
        try:
            self.count_limits_changed.emit(int(count_limits))
        except ValueError as error:
            print(f"Не удалось преобразовать к дроби: {error}")
