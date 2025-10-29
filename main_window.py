from PySide6.QtCore import Signal
from PySide6.QtGui import QRegularExpressionValidator, QFont, Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QTableView, QPushButton, \
    QHeaderView, QFrame, QScrollArea, QTabWidget, QMainWindow

from condition_widget import ConditionWidget
from method import Method
from simplex_method_backend import SimplexMethodSolver
from simplex_tab import SimplexTab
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
        print("Поступил сигнал решить метод искуственного базиса")
        for i in range(0, 12):
            self.simplex_tab.add_table(limits)