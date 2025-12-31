from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap, QIcon
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QToolButton, QStyle

from backend.supporting_functions import Helper


class AboutApplicationTab(QWidget):
    """
    Компонент, реализующий страницу о приложении
    """
    font_title = 22
    medium_font_size = 20
    small_font_size = 18
    data_width = 900
    size_margin = 10
    space_large = 60
    space_medium = 30
    space_small = 20
    height_space = 60

    signal_to_show_exit_dialog = Signal()

    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(self.size_margin, self.size_margin, self.size_margin, self.size_margin)

        button_exit = QToolButton()
        button_exit.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserStop)))
        button_exit.setToolTip("Выход")
        self.main_layout.addWidget(button_exit, 0, Qt.AlignmentFlag.AlignRight)
        self.main_layout.addSpacing(self.height_space // 3)
        button_exit.clicked.connect(lambda _: self.signal_to_show_exit_dialog.emit())

        title = QLabel("О приложении")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        font.setPixelSize(self.font_title)
        title.setFont(font)
        self.main_layout.addWidget(title)
        self.main_layout.addSpacing(self.space_medium)

        self.instruction_layout = QVBoxLayout()
        self.instruction_layout.setContentsMargins(self.size_margin, self.size_margin, self.size_margin,
                                                   self.size_margin
                                                   )
        self.base_simplex_layout = QVBoxLayout()
        self.artificial_simplex_layout = QVBoxLayout()
        self.graphic_2d_method_layout = QVBoxLayout()
        self.graphic_3d_method_layout = QVBoxLayout()
        self.main_layout.addLayout(self.instruction_layout)
        self.add_instruction()

        about_application_label = QLabel()
        about_application_label.setOpenExternalLinks(True)
        about_application_label.setText(Helper.get_about_application_data())
        about_application_label.setContentsMargins(self.size_margin, self.size_margin, self.size_margin,
                                                   self.size_margin)
        self.main_layout.addWidget(about_application_label)

        self.data_about_author_layout = QVBoxLayout()
        self.data_about_author_layout.setContentsMargins(self.size_margin, self.size_margin, self.size_margin,
                                                         self.size_margin)
        self.add_data_about_author()
        self.main_layout.addSpacing(2 * self.size_margin)
        self.main_layout.addLayout(self.data_about_author_layout)

        self.setLayout(self.main_layout)

    def add_data_about_author(self):
        """
        Реализует добавление информации об авторе
        """
        title = QLabel("Автор")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("color: #006400;")
        font_title = QFont()
        font_title.setBold(True)
        font_title.setPixelSize(self.medium_font_size)
        title.setFont(font_title)
        self.data_about_author_layout.addWidget(title)
        self.data_about_author_layout.addSpacing(self.space_small)

        font_data = QFont()
        font_data.setPixelSize(self.small_font_size)
        author_label = QLabel("Короткова Мария, ИВТ-31 (2025-2026 год)")
        author_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        author_label.setFont(font_data)
        self.data_about_author_layout.addWidget(author_label)
        self.data_about_author_layout.addSpacing(self.space_small)

        cat_pixmap = QPixmap(Helper.get_absolute_path("resources/cat_with_laptop.jpg"))
        cat_pic = QLabel()
        cat_pic.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        cat_pic.setPixmap(
            cat_pixmap.scaled(self.height() // 2, self.width() // 2, Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.data_about_author_layout.addWidget(cat_pic)
        self.data_about_author_layout.addSpacing(self.space_medium)

    def add_instruction(self):
        """
        Реализует добавление всех инструкций (метод искуственного
        базиса, классический симплекс метод, графический 2D и 3D способы)
        """
        self.instruction_layout.addSpacing(self.space_medium)
        self.add_base_simplex_method_instruction()
        self.add_artificial_method_instruction()
        self.add_graphic_method_instruction_2d()
        self.add_graphic_method_instruction_3d()
        self.instruction_layout.addLayout(self.base_simplex_layout)
        self.instruction_layout.addLayout(self.artificial_simplex_layout)
        self.instruction_layout.addLayout(self.graphic_2d_method_layout)
        self.instruction_layout.addLayout(self.graphic_3d_method_layout)

    def add_graphic_method_instruction_3d(self):
        """
        Реализует создание инструкции по решению графическим 3D методом
        """
        title = QLabel("Как решить задачу графическим 3D методом?")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("color: #006400;")
        font_title = QFont()
        font_title.setBold(True)
        font_title.setPixelSize(self.medium_font_size)
        title.setFont(font_title)
        self.graphic_3d_method_layout.addWidget(title)
        self.graphic_3d_method_layout.addSpacing(self.space_large)

        font_data = QFont()
        font_data.setPixelSize(self.small_font_size)

        step_input_label = QLabel("Шаг 1. Ввод условий")
        step_input_label.setFont(font_data)
        self.graphic_3d_method_layout.addWidget(step_input_label)
        self.graphic_3d_method_layout.addSpacing(self.space_small)
        input_pixmap = QPixmap(Helper.get_absolute_path("resources/input_condition.png"))
        input_pic = QLabel()
        input_pic.setPixmap(
            input_pixmap.scaled(self.height() // 2, self.width() // 2, Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_3d_method_layout.addWidget(input_pic)
        self.graphic_3d_method_layout.addSpacing(self.space_medium)

        step_solve_label = QLabel("Шаг 2. Выбор варианта решения")
        step_solve_label.setFont(font_data)
        self.graphic_3d_method_layout.addWidget(step_solve_label)
        self.graphic_3d_method_layout.addSpacing(self.space_small)

        condition_pixmap = QPixmap(Helper.get_absolute_path("resources/condition_graphic_method_3d.png"))
        condition_pic = QLabel()
        condition_pic.setPixmap(
            condition_pixmap.scaled(self.height() // 2, self.width() // 2,
                                    Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_3d_method_layout.addWidget(condition_pic)
        self.graphic_3d_method_layout.addSpacing(self.space_medium)

        input_dialog_label = QLabel("Шаг 3. Ввод базиса")
        input_dialog_label.setFont(font_data)
        self.graphic_3d_method_layout.addWidget(input_dialog_label)
        self.graphic_3d_method_layout.addSpacing(self.space_small)

        input_dialog_pixmap = QPixmap(Helper.get_absolute_path("resources/input_dialog.png"))
        input_dialog_pic = QLabel()
        input_dialog_pic.setPixmap(
            input_dialog_pixmap.scaled(self.height() // 2, self.width() // 2,
                                       Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_3d_method_layout.addWidget(input_dialog_pic)
        self.graphic_3d_method_layout.addSpacing(self.space_medium)

        step_receive_solution_label = QLabel("Шаг 4. Получение решения")
        step_receive_solution_label.setFont(font_data)
        self.graphic_3d_method_layout.addWidget(step_receive_solution_label)
        self.graphic_3d_method_layout.addSpacing(self.space_small)

        solution_pixmap = QPixmap(Helper.get_absolute_path("resources/solve_graphic_method_3d.png"))
        solution_pic = QLabel()
        solution_pic.setPixmap(solution_pixmap.scaled(self.height() // 2, self.width() // 2,
                                                      Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_3d_method_layout.addWidget(solution_pic)
        self.graphic_3d_method_layout.addSpacing(self.space_medium)

    def add_graphic_method_instruction_2d(self):
        """
        Реализует создание инструкции по решению графическим 2D методом
        """
        title = QLabel("Как решить задачу графическим 2D методом?")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("color: #006400;")
        font_title = QFont()
        font_title.setBold(True)
        font_title.setPixelSize(self.medium_font_size)
        title.setFont(font_title)
        self.graphic_2d_method_layout.addWidget(title)
        self.graphic_2d_method_layout.addSpacing(self.space_large)

        font_data = QFont()
        font_data.setPixelSize(self.small_font_size)

        step_input_label = QLabel("Шаг 1. Ввод условий")
        step_input_label.setFont(font_data)
        self.graphic_2d_method_layout.addWidget(step_input_label)
        self.graphic_2d_method_layout.addSpacing(self.space_small)
        input_pixmap = QPixmap(Helper.get_absolute_path("resources/input_condition.png"))
        input_pic = QLabel()
        input_pic.setPixmap(
            input_pixmap.scaled(self.height() // 2, self.width() // 2, Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_2d_method_layout.addWidget(input_pic)
        self.graphic_2d_method_layout.addSpacing(self.space_medium)

        step_solve_label = QLabel("Шаг 2. Выбор варианта решения")
        step_solve_label.setFont(font_data)
        self.graphic_2d_method_layout.addWidget(step_solve_label)
        self.graphic_2d_method_layout.addSpacing(self.space_small)

        condition_pixmap = QPixmap(Helper.get_absolute_path("resources/condition_graphic_method_2d.png"))
        condition_pic = QLabel()
        condition_pic.setPixmap(
            condition_pixmap.scaled(self.height() // 2, self.width() // 2,
                                    Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_2d_method_layout.addWidget(condition_pic)
        self.graphic_2d_method_layout.addSpacing(self.space_medium)

        input_dialog_label = QLabel("Шаг 3. Ввод базиса")
        input_dialog_label.setFont(font_data)
        self.graphic_2d_method_layout.addWidget(input_dialog_label)
        self.graphic_2d_method_layout.addSpacing(self.space_small)

        input_dialog_pixmap = QPixmap(Helper.get_absolute_path("resources/input_dialog.png"))
        input_dialog_pic = QLabel()
        input_dialog_pic.setPixmap(
            input_dialog_pixmap.scaled(self.height() // 2, self.width() // 2,
                                       Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_2d_method_layout.addWidget(input_dialog_pic)
        self.graphic_2d_method_layout.addSpacing(self.space_medium)

        step_receive_solution_label = QLabel("Шаг 4. Получение решения")
        step_receive_solution_label.setFont(font_data)
        self.graphic_2d_method_layout.addWidget(step_receive_solution_label)
        self.graphic_2d_method_layout.addSpacing(self.space_small)

        solution_pixmap = QPixmap(Helper.get_absolute_path("resources/solve_graphic_method_2d.png"))
        solution_pic = QLabel()
        solution_pic.setPixmap(solution_pixmap.scaled(self.height() // 2, self.width() // 2,
                                                      Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.graphic_2d_method_layout.addWidget(solution_pic)
        self.graphic_2d_method_layout.addSpacing(self.space_medium)

    def add_artificial_method_instruction(self):
        """
        Реализует создание инструкции по решению методом искуственного базиса
        """
        font_title = QFont()
        font_title.setPixelSize(self.medium_font_size)
        font_title.setBold(True)
        title = QLabel("Как решить задачу методом искуственного базиса?")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("color: #006400;")
        title.setFont(font_title)
        self.artificial_simplex_layout.addWidget(title)
        self.artificial_simplex_layout.addSpacing(self.space_large)

        font_data = QFont()
        font_data.setPixelSize(self.small_font_size)

        step_input_label = QLabel("Шаг 1. Ввод условий")
        step_input_label.setFont(font_data)
        self.artificial_simplex_layout.addWidget(step_input_label)
        self.artificial_simplex_layout.addSpacing(self.space_small)

        input_pixmap = QPixmap(Helper.get_absolute_path("resources/input_condition.png"))
        input_pic = QLabel()
        input_pic.setPixmap(
            input_pixmap.scaled(self.height() // 2, self.width() // 2, Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.artificial_simplex_layout.addWidget(input_pic)
        self.artificial_simplex_layout.addSpacing(self.space_medium)

        step_solve_label = QLabel("Шаг 2. Выбор варианта решения")
        step_solve_label.setFont(font_data)
        self.artificial_simplex_layout.addWidget(step_solve_label)
        self.artificial_simplex_layout.addSpacing(self.space_small)

        condition_pixmap = QPixmap(Helper.get_absolute_path("resources/artificial_conditions.png"))
        condition_pic = QLabel()
        condition_pic.setPixmap(
            condition_pixmap.scaled(self.height() // 2, self.width() // 2,
                                    Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.artificial_simplex_layout.addWidget(condition_pic)
        self.artificial_simplex_layout.addSpacing(self.space_medium)

        automatic_simplex_method_label = QLabel("Шаг 3.1. Автоматическое решение")
        automatic_simplex_method_label.setFont(font_data)
        self.artificial_simplex_layout.addWidget(automatic_simplex_method_label)
        self.artificial_simplex_layout.addSpacing(self.space_small)

        automatic_method_pixmap = QPixmap(Helper.get_absolute_path("resources/automatic_artificial_method.png"))
        automatic_method_pic = QLabel()
        automatic_method_pic.setPixmap(
            automatic_method_pixmap.scaled(self.height() // 2, self.width() // 2,
                                           Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.artificial_simplex_layout.addWidget(automatic_method_pic)
        self.artificial_simplex_layout.addSpacing(self.space_medium)

        step_by_step_method_label = QLabel("Шаг 3.2. Пошаговое решение")
        step_by_step_method_label.setFont(font_data)
        self.artificial_simplex_layout.addWidget(step_by_step_method_label)
        self.artificial_simplex_layout.addSpacing(self.space_small)

        step_by_step_pixmap = QPixmap(Helper.get_absolute_path("resources/step_by_step_artificial_method.png"))
        step_by_step_pic = QLabel()
        step_by_step_pic.setPixmap(
            step_by_step_pixmap.scaled(self.height() // 2, self.width() // 2,
                                       Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.artificial_simplex_layout.addWidget(step_by_step_pic)
        self.artificial_simplex_layout.addSpacing(self.space_medium)

    def add_base_simplex_method_instruction(self):
        """
        Реализует создание инструкции по решению классическим симплекс методом
        """
        title = QLabel("Как решить задачу классическим симплекс-методом?")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("color: #006400;")
        self.base_simplex_layout.addWidget(title)
        self.base_simplex_layout.addSpacing(self.space_large)
        font_title = QFont()
        font_title.setBold(True)
        font_title.setPixelSize(self.medium_font_size)
        title.setFont(font_title)

        font_data = QFont()
        font_data.setPixelSize(self.small_font_size)

        step_input_label = QLabel("Шаг 1. Ввод условий")
        step_input_label.setFont(font_data)
        self.base_simplex_layout.addWidget(step_input_label)
        self.base_simplex_layout.addSpacing(self.space_small)

        input_pixmap = QPixmap(Helper.get_absolute_path("resources/input_condition.png"))
        input_pic = QLabel()
        input_pic.setPixmap(
            input_pixmap.scaled(self.height() // 2, self.width() // 2, Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.base_simplex_layout.addWidget(input_pic)
        self.base_simplex_layout.addSpacing(self.space_medium)

        step_solve_label = QLabel("Шаг 2. Выбор варианта решения")
        step_solve_label.setFont(font_data)
        self.base_simplex_layout.addWidget(step_solve_label)
        self.base_simplex_layout.addSpacing(self.space_small)

        condition_pixmap = QPixmap(Helper.get_absolute_path("resources/base_method_condition.png"))
        condition_pic = QLabel()
        condition_pic.setPixmap(
            condition_pixmap.scaled(self.height() // 2, self.width() // 2,
                                    Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.base_simplex_layout.addWidget(condition_pic)
        self.base_simplex_layout.addSpacing(self.space_medium)

        input_dialog_label = QLabel("Шаг 3. Ввод базиса")
        input_dialog_label.setFont(font_data)
        self.base_simplex_layout.addWidget(input_dialog_label)
        self.base_simplex_layout.addSpacing(self.space_small)

        input_dialog_pixmap = QPixmap(Helper.get_absolute_path("resources/input_dialog.png"))
        input_dialog_pic = QLabel()
        input_dialog_pic.setPixmap(
            input_dialog_pixmap.scaled(self.height() // 2, self.width() // 2,
                                       Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.base_simplex_layout.addWidget(input_dialog_pic)
        self.base_simplex_layout.addSpacing(self.space_medium)

        automatic_simplex_method_label = QLabel("Шаг 4.1. Автоматическое решение")
        automatic_simplex_method_label.setFont(font_data)
        self.base_simplex_layout.addWidget(automatic_simplex_method_label)
        self.base_simplex_layout.addSpacing(self.space_small)

        automatic_method_pixmap = QPixmap(Helper.get_absolute_path("resources/automatic_base_simplex_method.png"))
        automatic_method_pic = QLabel()
        automatic_method_pic.setPixmap(
            automatic_method_pixmap.scaled(self.height() // 2, self.width() // 2,
                                           Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.base_simplex_layout.addWidget(automatic_method_pic)
        self.base_simplex_layout.addSpacing(self.space_medium)

        step_by_step_method_label = QLabel("Шаг 4.2. Пошаговое решение")
        step_by_step_method_label.setFont(font_data)
        self.base_simplex_layout.addWidget(step_by_step_method_label)
        self.base_simplex_layout.addSpacing(self.space_small)

        step_by_step_pixmap = QPixmap(Helper.get_absolute_path("resources/step_by_step_simplex.png"))
        step_by_step_pic = QLabel()
        step_by_step_pic.setPixmap(
            step_by_step_pixmap.scaled(self.height() // 2, self.width() // 2,
                                       Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        self.base_simplex_layout.addWidget(step_by_step_pic)
        self.base_simplex_layout.addSpacing(self.space_medium)
