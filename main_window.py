import copy
from fractions import Fraction

from PySide6.QtGui import QIcon, QFont
from PySide6.QtWidgets import QVBoxLayout, QScrollArea, QTabWidget, QMainWindow, QHBoxLayout, QPushButton, QWidget, \
    QStyle
from PySide6.QtCore import Signal

from backend.graphic_method_backend import GraphicMethodBackend
from tabs.about_application_tab import AboutApplicationTab
from dialogs.exit_dialog import ExitDialog
from tabs.graphic_2d_tab import GraphicTab2D
from dialogs.input_base_dialog import InputBaseDialog
from method import Method
from backend.simplex_method_backend import SimplexMethodSolver
from tabs.graphic_3d_tab import GraphicTab3D
from tabs.simplex_tab import SimplexTab
from backend.supporting_functions import Helper
from tabs.task_condition_tab import TaskConditionTab
from dialogs.warning_step_by_step_graphic_dialog import WarningStepByStepGraphicDialog


class MainWindow(QMainWindow):
    """
    Главное окно приложения
    """
    height = 1300
    width = 800
    simplex_space = 100
    button_space = 50
    button_width = 300
    signal_to_close_app = Signal()

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        self.setMinimumSize(self.height, self.width)

        self.__function = []
        self.__limits = []
        self.__free_coefficient = Fraction(0, 1)
        self.__used_basis = []
        self.__simplex_table = []
        self.__start_simplex_table = []
        self.__all_simplex_tables = []
        self.__method = Method.MINIMIZE
        self.__is_automatic_solve = False
        self.__is_base_simplex_method = False

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.simplex_method_solver = SimplexMethodSolver()

        self.problem_condition_tab = TaskConditionTab()
        self.problem_condition_tab.signal_to_show_exit_dialog.connect(self.show_exit_dialog)

        problem_condition_layout = QVBoxLayout()
        self.problem_condition_tab.setLayout(problem_condition_layout)
        self.tabs.addTab(self.problem_condition_tab, "Условия задания")
        self.problem_condition_tab.signal_to_solve_artificial_base_method.connect(
            self.on_signal_to_solve_artificial_base_method)
        self.problem_condition_tab.signal_to_solve_artificial_method_step_by_step.connect(
            self.on_signal_to_solve_artificial_method_step_by_step)
        self.problem_condition_tab.signal_to_base_simplex_method_step_by_step.connect(
            self.on_signal_to_solve_simplex_method_step_by_step)
        self.problem_condition_tab.signal_to_solve_simplex_base_method.connect(self.on_signal_to_solve_base_method)
        self.problem_condition_tab.signal_to_solve_graphic_2d_method.connect(self.on_signal_to_solve_graphic_2d_method)
        self.problem_condition_tab.signal_to_solve_graphic_3d_method.connect(self.on_signal_to_solve_graphic_3d_method)

        self.simplex_method_solver.support_simplex_table_received.connect(self.add_new_simplex_table)
        self.simplex_method_solver.basis_found_in_artificial_method.connect(self.on_basis_found_in_artificial_method)
        self.simplex_method_solver.simplex_table_to_a_new_step_received.connect(self.add_new_simplex_table)
        self.simplex_method_solver.basis_found_in_move_simplex_method.connect(
            self.on_basis_found_in_move_simplex_method)
        self.simplex_method_solver.answer_on_simplex_method_received.connect(self.on_answer_in_simplex_method_received)
        self.simplex_method_solver.report_received.connect(self.on_report_received)
        self.simplex_method_solver.start_table_received.connect(self.on_start_simplex_table_received)

        self.simplex_layout = QVBoxLayout()
        self.simplex_tab = SimplexTab()
        buttons_layout = QHBoxLayout()
        font_button = QFont()
        font_button.setPixelSize(18)
        self.button_next = QPushButton("Вперёд")
        self.button_next.setFixedWidth(self.button_width)
        self.button_next.setFont(font_button)
        self.button_next.clicked.connect(self.simplex_tab.on_button_next_clicked)
        self.button_next.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowRight)))
        buttons_layout.addWidget(self.button_next)
        buttons_layout.addSpacing(self.button_space)
        self.button_previous = QPushButton("Назад")
        self.button_previous.setFont(font_button)
        self.button_previous.setFixedWidth(self.button_width)
        self.button_previous.clicked.connect(lambda _: self.simplex_tab.signal_to_move_prev_basis.emit())
        self.button_previous.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowLeft)))
        buttons_layout.addWidget(self.button_previous)
        self.simplex_layout.addWidget(self.simplex_tab)
        self.simplex_layout.addSpacing(self.simplex_space)
        self.simplex_layout.addLayout(buttons_layout)
        self.simplex_layout.addSpacing(self.simplex_space // 2)
        self.simplex_widget = QWidget()
        self.simplex_widget.setLayout(self.simplex_layout)

        self.simplex_tab.signal_to_move_next_basis.connect(lambda positions: self.move_to_next_basis(positions))
        self.simplex_tab.signal_to_move_prev_basis.connect(self.move_to_prev_basis)
        self.simplex_tab.signal_to_change_enabled_next_button.connect(
            lambda is_enabled: self.button_next.setEnabled(is_enabled))
        self.simplex_tab.signal_to_change_enabled_prev_button.connect(
            lambda is_enabled: self.button_previous.setEnabled(is_enabled))
        self.scroll_area_simplex_tables = QScrollArea()
        self.scroll_area_simplex_tables.setWidgetResizable(True)
        self.scroll_area_simplex_tables.setWidget(self.simplex_widget)
        self.tabs.addTab(self.scroll_area_simplex_tables, "Симплекс метод")
        self.tabs.setTabEnabled(1, False)

        self.simplex_tab.signal_to_show_exit_dialog.connect(self.show_exit_dialog)

        self.graphic_method_backend = GraphicMethodBackend()
        self.graphic_tab_2d = GraphicTab2D()
        self.scroll_area_graphic_tab_2d = QScrollArea()
        self.scroll_area_graphic_tab_2d.setWidgetResizable(True)
        self.scroll_area_graphic_tab_2d.setWidget(self.graphic_tab_2d)
        self.tabs.addTab(self.scroll_area_graphic_tab_2d, "Графический 2D метод")
        self.tabs.setTabEnabled(2, False)
        self.graphic_method_backend.report_received.connect(self.on_graphic_method_report_received)

        self.graphic_tab_2d.signal_to_show_exit_dialog.connect(self.show_exit_dialog)

        self.graphic_tab_3d = GraphicTab3D()
        self.scroll_area_graphic_tab_3d = QScrollArea()
        self.scroll_area_graphic_tab_3d.setWidgetResizable(True)
        self.scroll_area_graphic_tab_3d.setWidget(self.graphic_tab_3d)
        self.tabs.addTab(self.scroll_area_graphic_tab_3d, "Графический 3D метод")
        self.tabs.setTabEnabled(3, False)

        self.graphic_tab_3d.signal_to_show_exit_dialog.connect(self.show_exit_dialog)

        self.about_application_tab = AboutApplicationTab()
        self.scroll_area_about_page = QScrollArea()
        self.scroll_area_about_page.setWidgetResizable(True)
        self.scroll_area_about_page.setWidget(self.about_application_tab)
        self.tabs.addTab(self.scroll_area_about_page, "О приложении")

        self.about_application_tab.signal_to_show_exit_dialog.connect(self.show_exit_dialog)

        self.input_basis_dialog = InputBaseDialog()
        self.input_basis_dialog.basis_is_selected.connect(self.on_basis_selected)

        self.exit_dialog = ExitDialog()
        self.exit_dialog.signal_to_close_app.connect(lambda: self.signal_to_close_app.emit())

        self.warning_graphic_dialog = WarningStepByStepGraphicDialog()
        self.problem_condition_tab.signal_to_show_warning_graphic_dialog.connect(
            lambda: self.show_warning_graphic_dialog())

    def show_warning_graphic_dialog(self):
        """
        Открывает диалог-предупреждение для графического метода
        """
        self.warning_graphic_dialog.show()

    def on_graphic_method_report_received(self, report):
        """
        Реализует добавление отчета для графического метода
        :param report: репорт
        """
        method_solve = self.problem_condition_tab.task_parameters.method_solve_box.currentIndex()

        match method_solve:
            case 0:
                return
            case 1:
                return
            case 2:
                self.graphic_tab_2d.clear()
                self.graphic_tab_2d.add_exit_button()
                self.graphic_tab_2d.add_title()
                self.graphic_tab_2d.add_report(report)
                if self.tabs.currentIndex() != 2:
                    self.tabs.setCurrentIndex(2)
                    self.tabs.setTabEnabled(2, True)
                return
            case 3:
                self.graphic_tab_3d.clear()
                self.graphic_tab_3d.add_exit_button()
                self.graphic_tab_3d.add_title()
                self.graphic_tab_3d.add_report(report)
                if self.tabs.currentIndex() != 3:
                    self.tabs.setCurrentIndex(3)
                    self.tabs.setTabEnabled(3, True)
                return

    def show_exit_dialog(self):
        """
        Открывает диалог завершения работ приложения
        """
        self.exit_dialog.show()

    def add_buttons(self):
        """
        Делает видимыми кнопки для интерактивного взаимодействия на табе симплекс метода
        """
        self.button_next.setVisible(True)
        self.button_next.setEnabled(True)
        self.button_previous.setVisible(True)

    def remove_buttons(self):
        """
        Делает невидимыми кнопки для интерактивного взаимодействия на табе смплекс метода
        """
        self.button_next.setVisible(False)
        self.button_previous.setVisible(False)

    def on_start_simplex_table_received(self, simplex_table):
        """
        Обработчик события - получения новой симплекс таблицы на этапе решения
        :param simplex_table: симплекс-таблица
        """
        self.__start_simplex_table = simplex_table
        self.__all_simplex_tables.append(simplex_table)

    def move_to_next_basis(self, positions):
        """
        Реализует переход к следующему базису (изменение на новый индекс переменной в базисе по позиции)
        :param positions: позиция в базисе переменной, на который будет подобрана новая переменная в базис
        """
        if not positions:
            # Автоматический подбор
            if self.__is_base_simplex_method:
                result_move = self.simplex_method_solver.implement_simplex_move(self.__used_basis[-1],
                                                                                self.__simplex_table,
                                                                                self.__used_basis)
                self.simplex_method_solver.check_answer_to_base_simplex_method(result_move, self.__method, self.__free_coefficient)
            else:
                result_move = self.simplex_method_solver.implement_simplex_move(self.__used_basis[-1],
                                                                                self.__simplex_table,
                                                                                self.__used_basis)
                optimal_basis = self.simplex_method_solver.check_answer_to_artificial_basis_method(result_move,
                                                                                                   self.__start_simplex_table)

                # Если решение методом искуственного базиса не закончено => выход
                if not optimal_basis:
                    return

                # Метод искуственного базиса закончен => переводим изначальную таблицу к базису, найденному
                # на этом этапе
                self.__used_basis = [optimal_basis]
                self.simplex_method_solver.solve_simplex_method_step_by_step(copy.deepcopy(self.__function),
                                                                             copy.deepcopy(self.__limits),
                                                                             self.__method,
                                                                             optimal_basis, self.__used_basis)
                self.__is_base_simplex_method = True
        else:
            # Решение с новым базисом
            row = positions[0]
            column = positions[1]

            print("ИСПОЛЬЗОВАННЫЕ БАЗИСЫ", self.__used_basis)

            print("ЭТО БАЗОВЫЙ СИМПЛЕКС МЕТОД", self.__is_base_simplex_method)

            basis = copy.deepcopy(self.__used_basis[-1])
            basis[row] = column

            if self.__is_base_simplex_method:
                self.simplex_method_solver.implement_base_simplex_move_with_select_basis(basis, self.__simplex_table,
                                                                                         self.__used_basis,
                                                                                         self.__method, self.__free_coefficient)
            else:
                result_move = self.simplex_method_solver.implement_artificial_simplex_move_with_select_basis(basis,
                                                                                                             self.__simplex_table,
                                                                                                             self.__used_basis,
                                                                                                             self.__start_simplex_table)

                if not result_move[0]:
                    return

                optimal_basis = result_move[1]

                print("ОПТИМАЛЬНЫЙ БАЗИС", optimal_basis)

                # Если решение методом искуственного базиса не закончено => выход
                if not optimal_basis:
                    return

                # Метод искуственного базиса закончен => переводим изначальную таблицу к базису, найденному
                # на этом этапе
                self.__used_basis = [optimal_basis]
                self.simplex_method_solver.solve_simplex_method_step_by_step(copy.deepcopy(self.__function),
                                                                             copy.deepcopy(self.__limits),
                                                                             self.__method,
                                                                             optimal_basis, self.__used_basis)
                self.__is_base_simplex_method = True

    def move_to_prev_basis(self):
        """
        Реализует переход к предыдущему базису
        """

        if self.simplex_tab.main_layout.count() <= 5:
            return

        if not self.simplex_tab.remove_last_table():
            return

        self.__used_basis = self.__used_basis[:-1]
        self.__all_simplex_tables = self.__all_simplex_tables[:-1]
        self.__simplex_table = self.__all_simplex_tables[-1]

    def on_report_received(self, report):
        """
        Обработка сигнала - получения результата в симплекс метода (ошибки)
        :param report: результат (сообщение об ошибке)
        """
        self.simplex_tab.add_report(report)

    def on_signal_to_solve_graphic_3d_method(self, function, limits, method):
        """
        Реализует ообработку сигнала - начало решения графической 3D задачи
        :param function: целевая функция
        :param limits: список ограничений
        :param method: метод (минимизировать, максимизировать)
        """
        self.__function = function
        self.__limits = limits
        self.__method = method

        print("НАЧАЛО РЕШЕНИЯ 3Д МЕТОДА")
        Helper.print_matrix([self.__function])
        Helper.print_matrix(self.__limits)

        count_variables_in_task = len(limits[0]) - 1
        count_variables_in_basis = Helper.get_rang_matrix(copy.deepcopy(limits))[0]

        self.input_basis_dialog.update_count_variables_in_basis(count_variables_in_basis)
        self.input_basis_dialog.update_count_variables_in_task(count_variables_in_task)
        self.input_basis_dialog.clear_basis_line()

        self.input_basis_dialog.open()

    def on_signal_to_solve_graphic_2d_method(self, function, limits, method):
        """
        Реализует обработку сигнала - начало решения графической 2D задачи
        :param function: уелевая функция
        :param limits: список ограничений
        :param method: метод (минизировать, максимизировать)
        """
        self.__function = function
        self.__limits = limits
        self.__method = method

        count_variables_in_task = len(limits[0]) - 1
        count_variables_in_basis = Helper.get_rang_matrix(copy.deepcopy(limits))[0]

        self.input_basis_dialog.update_count_variables_in_basis(count_variables_in_basis)
        self.input_basis_dialog.update_count_variables_in_task(count_variables_in_task)
        self.input_basis_dialog.clear_basis_line()

        self.input_basis_dialog.open()

    def on_signal_to_solve_artificial_base_method(self, function, limits, method):
        """
        Обработка сигнала о необходимости решить задачу методом искуственного базиса
        :param function: коэффициенты целевой функции
        :param limits: ограничения
        :param method: метод (минизировать, максимизировать)
        """
        self.__is_automatic_solve = True
        self.__is_base_simplex_method = False
        self.__function = function
        self.__limits = limits
        self.__method = method
        self.__free_coefficient = function[-1]
        self.__used_basis = []
        self.__all_simplex_tables = []
        self.__start_simplex_table = []
        self.simplex_tab.delete_all_widgets()
        self.remove_buttons()
        self.tabs.setTabEnabled(1, True)
        self.tabs.setCurrentIndex(1)
        self.simplex_method_solver.solve_artificial_basis_method(copy.deepcopy(function), copy.deepcopy(limits), method)

    def on_signal_to_solve_artificial_method_step_by_step(self, function, limits, method):
        """
        Обработчик события - запрос решения задачи методом искуственного базиса пошаговым способом
        :param function: целевая функция
        :param limits: список ограничений
        :param method: метод (минимизировать, максимизировать)
        """
        self.__is_automatic_solve = False
        self.__is_base_simplex_method = False
        self.__function = function
        self.__free_coefficient = function[-1]
        self.__limits = limits
        self.__method = method
        self.__used_basis = []
        self.__start_simplex_table = []
        self.__all_simplex_tables = []
        self.simplex_tab.delete_all_widgets()
        self.add_buttons()
        basis = self.simplex_method_solver.solve_artificial_basis_method_step_by_step(copy.deepcopy(self.__function),
                                                                                      copy.deepcopy(self.__limits),
                                                                                      method)
        self.__used_basis.append(basis)
        self.simplex_tab.task_end = False
        self.tabs.setTabEnabled(1, True)
        self.tabs.setCurrentIndex(1)

    def on_signal_to_solve_simplex_method_step_by_step(self, function, limits, method):
        """
        Обработчик события - запрос решения задачи методом искуственного базиса пошаговым способом
        :param function: целевая функция
        :param limits: список ограничений
        :param method: метод (минимизировать, максимизировать)
        """
        self.__is_automatic_solve = False
        self.__is_base_simplex_method = True
        self.simplex_tab.delete_all_widgets()
        self.add_buttons()

        self.__function = function
        self.__limits = limits
        self.__free_coefficient = function[-1]
        self.__method = method
        self.__used_basis = []
        self.__start_simplex_table = []
        self.__all_simplex_tables = []

        count_variables_in_task = len(limits[0]) - 1
        count_variables_in_basis = Helper.get_rang_matrix(limits)[0]

        self.input_basis_dialog.update_count_variables_in_basis(count_variables_in_basis)
        self.input_basis_dialog.update_count_variables_in_task(count_variables_in_task)
        self.input_basis_dialog.clear_basis_line()

        self.input_basis_dialog.open()

    def on_signal_to_solve_base_method(self, function, limits, method):
        """
        Обработка сигнала о необходимости решить задачу классическим симплекс-методом
        :param function: коэффициенты целевой функции
        :param limits: ограничения
        :param method: метод (минизировать, максимизировать)
        """
        self.__is_automatic_solve = True
        self.__is_base_simplex_method = True
        self.simplex_tab.delete_all_widgets()
        self.tabs.setTabEnabled(1, True)

        self.__function = function
        self.__free_coefficient = function[-1]
        self.__limits = limits
        self.__method = method
        self.__used_basis = []
        self.__start_simplex_table = []
        self.__all_simplex_tables = []

        count_variables_in_task = len(limits[0]) - 1
        count_variables_in_basis = Helper.get_rang_matrix(limits)[0]

        self.input_basis_dialog.update_count_variables_in_basis(count_variables_in_basis)
        self.input_basis_dialog.update_count_variables_in_task(count_variables_in_task)
        self.input_basis_dialog.clear_basis_line()

        self.input_basis_dialog.open()

    def on_answer_in_simplex_method_received(self, point, function):
        """
        Обработка сигнала - получение ответа при решении классическим симплекс методом
        :param point: точка, в которой достигается минимум / максимум функции
        :param function: значение минимума / максимума функции
        """
        self.simplex_tab.add_answer_on_simplex_method(point, function)

    def on_basis_selected(self, basis):
        """
        Обработка сигнала - получение базиса
        :param basis: базис
        """

        method_solve = self.problem_condition_tab.task_parameters.method_solve_box.currentIndex()

        match method_solve:
            case 0:
                # Метод искусственного базиса
                return
            case 1:
                # Симплекс метод классический
                self.simplex_tab.delete_all_widgets()
                self.tabs.setTabEnabled(1, True)

                if self.__is_automatic_solve:
                    self.remove_buttons()
                    self.tabs.setCurrentIndex(1)
                    self.__used_basis = [basis]
                    self.simplex_method_solver.solve_base_simplex_method(self.__function, self.__limits, basis,
                                                                         self.__method)
                else:
                    self.add_buttons()
                    self.tabs.setCurrentIndex(1)
                    self.__used_basis = [basis]
                    self.simplex_method_solver.solve_simplex_method_step_by_step(self.__function, self.__limits,
                                                                                 self.__method,
                                                                                 basis, self.__used_basis)
                return
            case 2:
                # Графический 2D метод
                result = self.graphic_method_backend.solve_2d(copy.deepcopy(self.__function), copy.deepcopy(self.__limits),
                                                              copy.deepcopy(self.__method), basis)

                if not result:
                    return

                self.graphic_tab_2d.function = result[0]
                self.graphic_tab_2d.limits = result[1]
                self.graphic_tab_2d.basis = result[2]
                self.graphic_tab_2d.peaks = result[3]
                self.graphic_tab_2d.points = result[4]
                self.graphic_tab_2d.classic_answer = result[5]
                self.graphic_tab_2d.integer_answer = result[6]

                self.graphic_tab_2d.clear()
                self.graphic_tab_2d.add_exit_button()
                self.graphic_tab_2d.add_title()
                self.graphic_tab_2d.paint_graph()

                self.tabs.setTabEnabled(2, True)
                self.tabs.setCurrentIndex(2)

            case 3:
                # Графический 3D методаз
                result = self.graphic_method_backend.solve_3d(copy.deepcopy(self.__function), copy.deepcopy(self.__limits),
                                                              copy.deepcopy(self.__method), basis)

                if not result:
                    return

                self.graphic_tab_3d.function = result[0]
                self.graphic_tab_3d.limits = result[1]
                self.graphic_tab_3d.basis = result[2]
                self.graphic_tab_3d.peaks = result[3]
                self.graphic_tab_3d.classic_answer = result[4]
                self.graphic_tab_3d.integer_answer = result[5]

                self.graphic_tab_3d.clear()
                self.graphic_tab_3d.add_exit_button()
                self.graphic_tab_3d.add_title()
                self.graphic_tab_3d.paint_graph()

                self.tabs.setTabEnabled(3, True)
                self.tabs.setCurrentIndex(3)






    def add_new_simplex_table(self, simplex_table, basis):
        """
        Реализует создание новой симплекс таблицы, образовавшейся в ходе решения задачи
        :param simplex_table: симплекс-таблица
        :param basis: базис
        """
        self.__simplex_table = copy.deepcopy(simplex_table)
        self.__all_simplex_tables.append(copy.deepcopy(simplex_table))
        self.__used_basis.append(copy.deepcopy(basis))
        self.simplex_tab.add_table(copy.deepcopy(simplex_table), copy.deepcopy(basis))

    def on_basis_found_in_artificial_method(self, point):
        """
        Обработка сигнала о получении опорного плана
        :param point: опорный план
        """
        self.simplex_tab.add_point_that_find_in_artificial_basis(point)

    def on_basis_found_in_move_simplex_method(self, row, column):
        """
        Обработка сигнала - получение нового базиса в ходе симплекс-метода
        :param row: строка (та, что соответствует ограничению - переменной, что выйдет из базиса)
        :param column: столбец (индекс переменной, которая войдет в базис)
        """
        self.simplex_tab.highlight_cell(row, column)
