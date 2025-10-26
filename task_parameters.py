from PySide6.QtGui import QRegularExpressionValidator, Qt, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QHBoxLayout, QLineEdit


class TaskParameters(QWidget):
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
        main_layout.addSpacing(60)

        validator_dimension = QRegularExpressionValidator("[1-9]|1[0-6]")

        layout_count_variable = QHBoxLayout()
        main_layout.addLayout(layout_count_variable)
        label_count_variable = QLabel("Количество переменных: ")
        layout_count_variable.addWidget(label_count_variable)
        input_line_count_variable = QLineEdit("3")
        input_line_count_variable.setMaxLength(2)
        input_line_count_variable.setValidator(validator_dimension)
        layout_count_variable.addWidget(input_line_count_variable)

        layout_count_limits = QHBoxLayout()
        main_layout.addLayout(layout_count_limits)
        label_count_limits = QLabel("Количество ограничений: ")
        layout_count_limits.addWidget(label_count_limits)
        input_line_count_limits = QLineEdit("3")
        input_line_count_variable.setMaxLength(2)
        input_line_count_limits.setValidator(validator_dimension)
        layout_count_limits.addWidget(input_line_count_limits)

        method_solve_layout = QVBoxLayout()
        label_choose_method = QLabel("Метод решения")
        method_solve_layout.addWidget(label_choose_method)
        method_solve_box = QComboBox()
        method_solve_box.addItems(["Метод искусственного базиса", "Базовый симплекс метод"])
        method_solve_layout.addWidget(method_solve_box)
        main_layout.addLayout(method_solve_layout)

        problem_optimization_layout = QVBoxLayout()
        label_problem_optimization = QLabel("Задача оптимизации")
        problem_optimization_layout.addWidget(label_problem_optimization)
        problem_optimization_box = QComboBox()
        problem_optimization_box.addItems(["Минимизировать", "Максимизировать"])
        problem_optimization_layout.addWidget(problem_optimization_box)
        main_layout.addLayout(problem_optimization_layout)
        problem_optimization_layout.addStretch()


        main_layout.addStretch()