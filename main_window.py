import copy

from PySide6.QtWidgets import QVBoxLayout, QScrollArea, QTabWidget, QMainWindow

from input_base_dialog import InputBaseDialog
from method import Method
from simplex_method_backend import SimplexMethodSolver
from simplex_tab import SimplexTab
from supporting_functions import Helper
from task_condition_tab import TaskConditionTab


class MainWindow(QMainWindow):
    """
    Главное окно приложения
    """
    height = 1300
    width = 800

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        self.setMinimumSize(self.height, self.width)

        self.__function = []
        self.__limits = []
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

        self.simplex_method_solver.support_simplex_table_received.connect(self.add_new_simplex_table)
        self.simplex_method_solver.basis_found_in_artificial_method.connect(self.on_basis_found_in_artificial_method)
        self.simplex_method_solver.simplex_table_to_a_new_step_received.connect(self.add_new_simplex_table)
        self.simplex_method_solver.basis_found_in_move_simplex_method.connect(
            self.on_basis_found_in_move_simplex_method)
        self.simplex_method_solver.answer_on_simplex_method_received.connect(self.on_answer_in_simplex_method_received)
        self.simplex_method_solver.report_received.connect(self.on_report_received)
        self.simplex_method_solver.start_table_received.connect(self.on_start_simplex_table_received)

        self.simplex_tab = SimplexTab()
        self.simplex_tab.signal_to_move_next_basis.connect(lambda positions: self.move_to_next_basis(positions))
        self.simplex_tab.signal_to_move_prev_basis.connect(self.move_to_prev_basis)
        self.scroll_area_simplex_tables = QScrollArea()
        self.scroll_area_simplex_tables.setWidgetResizable(True)
        self.scroll_area_simplex_tables.setWidget(self.simplex_tab)
        simplex_tab_layout = QVBoxLayout()
        self.scroll_area_simplex_tables.setLayout(simplex_tab_layout)
        self.tabs.addTab(self.scroll_area_simplex_tables, "Симплекс метод")

        self.input_basis_dialog = InputBaseDialog()
        self.input_basis_dialog.basis_is_selected.connect(self.on_basis_selected)

    def on_start_simplex_table_received(self, simplex_table):
        self.__start_simplex_table = simplex_table
        self.__all_simplex_tables.append(simplex_table)

    def move_to_next_basis(self, positions):
        if not positions:
            if self.__is_base_simplex_method:
                result_move = self.simplex_method_solver.implement_simplex_move(self.__used_basis[-1],
                                                                                self.__simplex_table,
                                                                                self.__used_basis)
                self.simplex_method_solver.check_answer_to_base_simplex_method(result_move, self.__method)
            else:
                result_move = self.simplex_method_solver.implement_simplex_move(self.__used_basis[-1],
                                                                                self.__simplex_table,
                                                                                self.__used_basis)
                self.simplex_method_solver.check_answer_to_artificial_basis_method(result_move,
                                                                                   self.__start_simplex_table)
        else:
            row = positions[0]
            column = positions[1]

            basis = copy.deepcopy(self.__used_basis[-1])
            basis[row] = column

            if self.__is_base_simplex_method:
                self.simplex_method_solver.implement_base_simplex_move_with_select_basis(basis, self.__simplex_table,
                                                                                         self.__used_basis,
                                                                                         self.__method)
            else:
                self.simplex_method_solver.implement_artificial_simplex_move_with_select_basis(basis,
                                                                                               self.__simplex_table,
                                                                                               self.__used_basis,
                                                                                               self.__start_simplex_table)

    def move_to_prev_basis(self):
        if not self.simplex_tab.remove_last_table():
            return

        if len(self.__all_simplex_tables) == 1:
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
        self.__used_basis = []
        self.__all_simplex_tables = []
        self.__start_simplex_table = []
        self.simplex_tab.delete_all_widgets()
        self.tabs.setCurrentIndex(1)
        self.simplex_tab.remove_buttons()
        self.simplex_method_solver.solve_artificial_basis_method(copy.deepcopy(function), copy.deepcopy(limits), method)

    def on_signal_to_solve_artificial_method_step_by_step(self, function, limits, method):
        self.__is_automatic_solve = False
        self.__is_base_simplex_method = False
        self.__function = function
        self.__limits = limits
        self.__method = method
        self.__used_basis = []
        self.__start_simplex_table = []
        self.__all_simplex_tables = []
        self.simplex_tab.delete_all_widgets()
        self.simplex_tab.add_buttons()
        self.simplex_method_solver.solve_artificial_basis_method_step_by_step(function, limits, method)
        self.tabs.setCurrentIndex(1)

    def on_signal_to_solve_simplex_method_step_by_step(self, function, limits, method):
        self.__is_automatic_solve = False
        self.__is_base_simplex_method = True
        self.simplex_tab.delete_all_widgets()
        self.simplex_tab.add_buttons()

        self.__function = function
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

        self.__function = function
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
        self.simplex_tab.delete_all_widgets()

        if self.__is_automatic_solve:
            self.simplex_tab.remove_buttons()
            self.tabs.setCurrentIndex(1)
            self.__used_basis = [basis]
            self.simplex_method_solver.solve_base_simplex_method(self.__function, self.__limits, basis, self.__method)
        else:
            self.simplex_tab.add_buttons()
            self.tabs.setCurrentIndex(1)
            self.__used_basis = [basis]
            self.simplex_method_solver.solve_simplex_method_step_by_step(self.__function, self.__limits, self.__method,
                                                                         basis, self.__used_basis)


    def add_new_simplex_table(self, simplex_table, basis):
        """
        Реализует создание новой симплекс таблицы, образовавшейся в ходе решения задачи
        :param simplex_table: симплекс-таблица
        :param basis: базис
        """
        self.__simplex_table = copy.deepcopy(simplex_table)
        self.__all_simplex_tables.append(copy.deepcopy(simplex_table))
        self.__used_basis.append(copy.deepcopy(basis))
        print("Добавили базис в таблицу", self.__used_basis)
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
