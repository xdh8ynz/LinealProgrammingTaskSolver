from PySide6.QtCore import Signal
from PySide6.QtGui import Qt, QIcon, QFont, QPixmap
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QFileDialog, QSpacerItem, QLabel, QStyle, \
    QToolButton

from widgets.condition_widget import ConditionWidget
from method import Method
from backend.supporting_functions import Helper
from widgets.task_parameters import TaskParameters


class TaskConditionTab(QWidget):
    """
    Виджет ввода условия задачи, выбора параметров решения
    """

    height = 1500
    width = 800
    margin_medium = 20
    margin_small = 10
    margin_large = 30
    height_space = 60
    button_width = 250
    space_between_buttons = 50
    space_after_image = 100
    font_size = 18
    signal_to_solve_artificial_base_method = Signal(list, list, Method)
    signal_to_solve_simplex_base_method = Signal(list, list, Method)
    signal_to_solve_artificial_method_step_by_step = Signal(list, list, Method)
    signal_to_base_simplex_method_step_by_step = Signal(list, list, Method)
    signal_to_solve_graphic_2d_method = Signal(list, list, Method)
    signal_to_solve_graphic_3d_method = Signal(list, list, Method)
    signal_to_show_warning_graphic_dialog = Signal()
    signal_to_show_exit_dialog = Signal()

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        self.setMinimumSize(self.height, self.width)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(self.margin_large, self.margin_large, self.margin_large, self.margin_large)
        self.setLayout(main_layout)

        button_exit = QToolButton()
        button_exit.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserStop)))
        button_exit.setToolTip("Выход")
        main_layout.addWidget(button_exit, 0, Qt.AlignmentFlag.AlignRight)
        main_layout.addSpacing(self.height_space // 3)
        button_exit.clicked.connect(lambda _: self.signal_to_show_exit_dialog.emit())

        condition_layout = QHBoxLayout()
        self.task_parameters = TaskParameters()
        self.task_parameters.count_variables_changed.connect(
            lambda count_variables: self.condition_widget.change_count_variables_in_tables(count_variables))
        self.task_parameters.count_limits_changed.connect(
            lambda count_limits: self.condition_widget.change_count_limits(count_limits))
        condition_layout.addWidget(self.task_parameters)
        label_image = QLabel()
        image = QPixmap(Helper.get_absolute_path("resources/background.png"))
        label_image.setPixmap(
            image.scaled(self.width//3, self.height//4 + self.height//25, Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        condition_layout.addSpacing(self.space_after_image)
        condition_layout.addWidget(label_image)
        main_layout.addLayout(condition_layout)

        main_layout.addSpacing(self.height_space)

        self.condition_widget = ConditionWidget()
        main_layout.addWidget(self.condition_widget)

        main_layout.addSpacing(self.height_space)

        font_button = QFont()
        font_button.setPixelSize(self.font_size)

        line_buttons_layout = QHBoxLayout()
        main_layout.addLayout(line_buttons_layout)
        line_buttons_layout.addSpacing(self.space_between_buttons)
        button_read_in_file = QPushButton("Считать из файла")
        button_read_in_file.setFont(font_button)
        button_read_in_file.setIcon(QIcon.fromTheme(QIcon.ThemeIcon.NThemeIcons.FolderOpen))
        button_read_in_file.setFixedWidth(self.button_width)
        line_buttons_layout.addWidget(button_read_in_file)
        button_write_in_file = QPushButton("Записать в файл")
        button_write_in_file.setFont(font_button)
        button_write_in_file.setIcon(QIcon.fromTheme(QIcon.ThemeIcon.NThemeIcons.FolderOpen))
        button_write_in_file.setFixedWidth(self.button_width)
        line_buttons_layout.addWidget(button_write_in_file)
        button_clear = QPushButton("Очистить")
        button_clear.setFont(font_button)
        button_clear.setFixedWidth(self.button_width)
        button_clear.setIcon(QIcon.fromTheme(QIcon.ThemeIcon.NThemeIcons.ViewRefresh))
        line_buttons_layout.addWidget(button_clear)
        button_solve = QPushButton("Решить")
        button_solve.setFont(font_button)
        button_solve.setFixedWidth(self.button_width)
        button_solve.setIcon(QIcon.fromTheme(QIcon.ThemeIcon.NThemeIcons.GoNext))
        line_buttons_layout.addWidget(button_solve)

        button_solve.clicked.connect(self.solve)
        button_clear.clicked.connect(self.clear)
        button_read_in_file.clicked.connect(self.read_conditions)
        button_write_in_file.clicked.connect(self.write_conditions)

        main_layout.addSpacerItem(QSpacerItem(self.margin_small, self.margin_small))

    def write_conditions(self):
        """
        Реализует запись условий задачи в файл
        """
        function = self.condition_widget.get_function()
        limits = self.condition_widget.get_limits()
        method = Method.MINIMIZE if self.task_parameters.problem_optimization_box.currentIndex() == 0 else Method.MAXIMIZE

        file_path, _ = QFileDialog.getSaveFileName(filter="(*.txt)")

        if file_path == "":
            return

        Helper.clear_file(file_path)
        Helper.write_task(file_path, function, limits, method)

    def read_conditions(self):
        """
        Реализует чтение условий задачи из файла
        """
        file_path, _ = QFileDialog.getOpenFileName(filter="(*.txt)")

        if file_path == "":
            return

        result_read = Helper.read_task_from_file(file_path)

        if not result_read:
            return

        number_variables = result_read[0]
        number_limits = result_read[1]
        self.task_parameters.input_line_count_variable.setText(str(number_variables))
        self.task_parameters.input_line_count_limits.setText(str(number_limits))

        self.condition_widget.function_model.update_data(result_read[2])
        self.condition_widget.limits_model.update_data(result_read[3])

        method = result_read[4]
        if method == Method.MINIMIZE:
            self.task_parameters.problem_optimization_box.setCurrentIndex(0)
        else:
            self.task_parameters.problem_optimization_box.setCurrentIndex(1)

    def clear(self):
        """
        Реализует очистку содержимых моделей функции и ограничений
        """
        self.condition_widget.clear_models()

    def solve(self):
        """
        Реализует решение исходной задачи методом искуственного базиса или классическим симплекс методом
        """
        index_problem_optimization = self.task_parameters.problem_optimization_box.currentIndex()

        if index_problem_optimization == 0:
            method = Method.MINIMIZE
        else:
            method = Method.MAXIMIZE

        type_task = self.task_parameters.method_solve_box.currentIndex()
        method_task = self.task_parameters.type_solve_box.currentIndex()

        if type_task == 0 and method_task == 0:
            self.signal_to_solve_artificial_base_method.emit(self.condition_widget.get_function(),
                                                             self.condition_widget.get_limits(), method)
        elif type_task == 1 and method_task == 0:
            self.signal_to_solve_simplex_base_method.emit(self.condition_widget.get_function(),
                                                          self.condition_widget.get_limits(), method)
        elif type_task == 0 and method_task == 1:
            self.signal_to_solve_artificial_method_step_by_step.emit(self.condition_widget.get_function(),
                                                                     self.condition_widget.get_limits(), method)
        elif type_task == 1 and method_task == 1:
            self.signal_to_base_simplex_method_step_by_step.emit(self.condition_widget.get_function(),
                                                                 self.condition_widget.get_limits(), method)
        elif type_task == 2 and method_task == 0:
            self.signal_to_solve_graphic_2d_method.emit(self.condition_widget.get_function(),
                                                        self.condition_widget.get_limits(), method)
        elif type_task == 2 and method_task == 1:
            self.signal_to_show_warning_graphic_dialog.emit()

        elif type_task == 3 and method_task == 0:
            self.signal_to_solve_graphic_3d_method.emit(self.condition_widget.get_function(),
                                                        self.condition_widget.get_limits(), method)
        elif type_task == 3 and method_task == 1:
            self.signal_to_show_warning_graphic_dialog.emit()
