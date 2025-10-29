from PySide6.QtCore import Signal
from PySide6.QtGui import QRegularExpressionValidator, QFont, Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QTableView, QPushButton, \
    QHeaderView, QFrame, QScrollArea, QTabWidget, QMainWindow

import simplex_method_backend
from condition_widget import ConditionWidget
from method import Method
from simplex_method_backend import SimplexMethodSolver
from simplex_tab import SimplexTab
from supporting_functions import Helper
from task_condition_tab import TaskConditionTab
from task_parameters import TaskParameters


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(1200, 800)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.problem_condition_tab = TaskConditionTab()
        problem_condition_layout = QVBoxLayout()
        self.problem_condition_tab.setLayout(problem_condition_layout)
        self.tabs.addTab(self.problem_condition_tab, "Условия задания")
        self.problem_condition_tab.signal_to_solve_artificial_base_method.connect(self.on_signal_to_solve_artificial_base_method)

        self.simplex_tab = SimplexTab()
        self.scroll_area_simplex_tables = QScrollArea()
        self.scroll_area_simplex_tables.setWidgetResizable(True)
        self.scroll_area_simplex_tables.setWidget(self.simplex_tab)
        simplex_tab_layout = QVBoxLayout()
        self.scroll_area_simplex_tables.setLayout(simplex_tab_layout)
        self.tabs.addTab(self.scroll_area_simplex_tables, "Симплекс метод")

    def on_signal_to_solve_artificial_base_method(self, function, limits, method):
        self.simplex_tab.delete_all_widgets()

        # Задача максимизации -> приводим её к зададаче минимизации
        if method == Method.MAXIMIZE:
            for i in range(0, len(function)):
                function[i] *= -1

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            print("Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна")
            return

        # Формируем таблицу для вспомогательной задачи
        count_variables = len(function) + rank_matrix - 1
        basis = [i for i in range(len(function) - 1, count_variables)]
        supporting_simplex_table = SimplexMethodSolver.create_supporting_simplex_table(limits, pos_zero_row, basis,
                                                                                       count_variables)

        self.simplex_tab.add_table(supporting_simplex_table, basis)