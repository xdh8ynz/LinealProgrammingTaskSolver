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
    height = 1200
    width = 800

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        self.setMinimumSize(self.height, self.width)

        self.__function = []
        self.__limits = []
        self.__method = Method.MINIMIZE

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.problem_condition_tab = TaskConditionTab()
        problem_condition_layout = QVBoxLayout()
        self.problem_condition_tab.setLayout(problem_condition_layout)
        self.tabs.addTab(self.problem_condition_tab, "Условия задания")
        self.problem_condition_tab.signal_to_solve_artificial_base_method.connect(
            self.on_signal_to_solve_artificial_base_method)
        self.problem_condition_tab.signal_to_solve_simplex_base_method.connect(self.on_signal_to_solve_base_method)

        self.simplex_method_solver = SimplexMethodSolver()
        self.simplex_method_solver.support_simplex_table_received.connect(self.add_new_simplex_table)
        self.simplex_method_solver.basis_found_in_artificial_method.connect(self.on_basis_found_in_artificial_method)
        self.simplex_method_solver.simplex_table_to_a_new_step_received.connect(self.add_new_simplex_table)
        self.simplex_method_solver.basis_found_in_move_simplex_method.connect(
            self.on_basis_found_in_move_simplex_method)
        self.simplex_method_solver.answer_on_simplex_method_received.connect(self.on_answer_in_simplex_method_received)
        self.simplex_method_solver.report_received.connect(self.on_report_received)

        self.simplex_tab = SimplexTab()
        self.scroll_area_simplex_tables = QScrollArea()
        self.scroll_area_simplex_tables.setWidgetResizable(True)
        self.scroll_area_simplex_tables.setWidget(self.simplex_tab)
        simplex_tab_layout = QVBoxLayout()
        self.scroll_area_simplex_tables.setLayout(simplex_tab_layout)
        self.tabs.addTab(self.scroll_area_simplex_tables, "Симплекс метод")

        self.input_basis_dialog = InputBaseDialog()
        self.input_basis_dialog.basis_is_selected.connect(self.on_basis_selected)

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
        self.__function = function
        self.__limits = limits
        self.__method = method
        self.simplex_tab.delete_all_widgets()
        self.simplex_method_solver.solve_artificial_basis_method(copy.deepcopy(function), copy.deepcopy(limits), method)
        self.tabs.setCurrentIndex(1)

    def on_signal_to_solve_base_method(self, function, limits, method):
        """
        Обработка сигнала о необходимости решить задачу классическим симплекс-методом
        :param function: коэффициенты целевой функции
        :param limits: ограничения
        :param method: метод (минизировать, максимизировать)
        """
        self.simplex_tab.delete_all_widgets()

        self.__function = function
        self.__limits = limits
        self.__method = method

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
        self.simplex_method_solver.solve_base_simplex_method(self.__function, self.__limits, basis, self.__method)
        self.tabs.setCurrentIndex(1)

    def add_new_simplex_table(self, simplex_table, basis):
        """
        Реализует создание новой симплекс таблицы, образовавшейся в ходе решения задачи
        :param simplex_table: симплекс-таблица
        :param basis: базис
        """
        print("попытка скопировать базис", basis)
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
