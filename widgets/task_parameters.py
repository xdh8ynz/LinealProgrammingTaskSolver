from PySide6.QtCore import Signal
from PySide6.QtGui import QRegularExpressionValidator, Qt, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QHBoxLayout, QLineEdit


class TaskParameters(QWidget):
    """
    Виджет, предоставляющий выбор параметров решения задачи
    """
    height_medium_space = 25
    height_large_space = 35
    height_small_space = 10
    length_line = 2
    width_line = 50
    width_combo_box = 350
    font_title_size = 22
    font_standard_size = 18
    count_variables_changed = Signal(int)
    count_limits_changed = Signal(int)

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)
        main_layout.addSpacing(self.height_medium_space)

        font_task_title = QFont()
        font_task_title.setPixelSize(self.font_title_size)
        font_task_title.setBold(True)

        font_parameters = QFont()
        font_parameters.setPixelSize(self.font_standard_size)

        title = QLabel("Параметры")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setFont(font_task_title)
        main_layout.addWidget(title)
        main_layout.addSpacing(self.height_large_space)

        validator_dimension = QRegularExpressionValidator("[1-9]|1[0-6]")

        layout_count_variable = QHBoxLayout()
        main_layout.addLayout(layout_count_variable)
        label_count_variable = QLabel("Количество переменных: ")
        label_count_variable.setFont(font_parameters)
        layout_count_variable.addWidget(label_count_variable)
        self.input_line_count_variable = QLineEdit("3")
        self.input_line_count_variable.setFont(font_parameters)
        self.input_line_count_variable.setMaxLength(self.length_line)
        self.input_line_count_variable.setValidator(validator_dimension)
        self.input_line_count_variable.textChanged.connect(lambda number: self.on_count_variables_change(number))
        self.input_line_count_variable.setFixedWidth(self.width_line)
        layout_count_variable.addWidget(self.input_line_count_variable)
        layout_count_variable.addStretch()

        main_layout.addSpacing(self.height_medium_space)

        layout_count_limits = QHBoxLayout()
        main_layout.addLayout(layout_count_limits)
        label_count_limits = QLabel("Количество ограничений: ")
        label_count_limits.setFont(font_parameters)
        layout_count_limits.addWidget(label_count_limits)
        self.input_line_count_limits = QLineEdit("3")
        self.input_line_count_limits.setFont(font_parameters)
        self.input_line_count_limits.setMaxLength(self.length_line)
        self.input_line_count_limits.setValidator(validator_dimension)
        self.input_line_count_limits.textChanged.connect(lambda number: self.on_count_limits_change(number))
        self.input_line_count_limits.setFixedWidth(self.width_line)
        layout_count_limits.addWidget(self.input_line_count_limits)
        layout_count_limits.addStretch()

        main_layout.addSpacing(self.height_medium_space)

        method_solve_layout = QVBoxLayout()
        label_choose_method = QLabel("Метод решения")
        label_choose_method.setFont(font_parameters)
        method_solve_layout.addWidget(label_choose_method)
        method_solve_layout.addSpacing(self.height_small_space)
        self.method_solve_box = QComboBox()
        self.method_solve_box.setFont(font_parameters)
        self.method_solve_box.addItems(
            ["Метод искусственного базиса", "Базовый симплекс метод", "Графический двумерный метод",
             "Графический трехмерный метод"])
        self.method_solve_box.setFixedWidth(self.width_combo_box)
        method_solve_layout.addWidget(self.method_solve_box)
        main_layout.addLayout(method_solve_layout)

        main_layout.addSpacing(self.height_medium_space)

        problem_optimization_layout = QVBoxLayout()
        label_problem_optimization = QLabel("Задача оптимизации")
        label_problem_optimization.setFont(font_parameters)
        problem_optimization_layout.addWidget(label_problem_optimization)
        problem_optimization_layout.addSpacing(self.height_small_space)
        self.problem_optimization_box = QComboBox()
        self.problem_optimization_box.addItems(["Минимизировать", "Максимизировать"])
        self.problem_optimization_box.setFont(font_parameters)
        self.problem_optimization_box.setFixedWidth(self.width_combo_box)
        problem_optimization_layout.addWidget(self.problem_optimization_box)
        main_layout.addLayout(problem_optimization_layout)
        problem_optimization_layout.addStretch()

        main_layout.addSpacing(self.height_medium_space)

        type_solve_layout = QVBoxLayout()
        main_layout.addLayout(type_solve_layout)
        label_solve = QLabel("Варианты решения")
        label_solve.setFont(font_parameters)
        type_solve_layout.addWidget(label_solve)
        type_solve_layout.addSpacing(self.height_small_space)
        self.type_solve_box = QComboBox()
        self.type_solve_box.addItems(["Автоматическое", "Пошаговое"])
        self.type_solve_box.setFont(font_parameters)
        self.type_solve_box.setFixedWidth(self.width_combo_box)
        type_solve_layout.addWidget(self.type_solve_box)
        type_solve_layout.addStretch()

        main_layout.addStretch()

    def on_count_variables_change(self, count_variables):
        """
        Обработчик изменения числа переменных задачи
        :param count_variables: количество переменных
        """
        try:
            self.count_variables_changed.emit(int(count_variables))
        except ValueError as error:
            print(f"Не удалось преобразовать к дроби значение: {error}")

    def on_count_limits_change(self, count_limits):
        """
        Обработчик изменения количества ограничений
        :param count_limits: количество ограничений
        """
        try:
            self.count_limits_changed.emit(int(count_limits))
        except ValueError as error:
            print(f"Не удалось преобразовать к дроби: {error}")
