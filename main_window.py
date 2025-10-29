from PySide6.QtCore import Signal
from PySide6.QtGui import QRegularExpressionValidator, QFont, Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QTableView, QPushButton, \
    QHeaderView, QFrame, QScrollArea

from condition_widget import ConditionWidget
from method import Method
from simpelx_method_widget import SimplexWidget
from simplex_method_backend import SimplexMethodSolver
from task_parameters import TaskParameters


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(1200, 800)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(20, 10, 20, 30)
        self.setLayout(main_layout)

        task_layout = QVBoxLayout()
        self.task_parameters = TaskParameters()
        self.task_parameters.count_variables_changed.connect(
            lambda count_variables: self.condition_widget.change_count_variables_in_tables(count_variables))
        self.task_parameters.count_limits_changed.connect(
            lambda count_limits: self.condition_widget.change_count_limits(count_limits))
        task_layout.addWidget(self.task_parameters, 0, Qt.AlignmentFlag.AlignRight)
        main_layout.addLayout(task_layout)

        main_layout.addSpacing(50)

        self.condition_widget = ConditionWidget()
        main_layout.addWidget(self.condition_widget)

        line_buttons_layout = QHBoxLayout()
        main_layout.addLayout(line_buttons_layout)
        button_clear = QPushButton("Очистить")
        button_clear.setFixedWidth(200)
        line_buttons_layout.addWidget(button_clear)
        line_buttons_layout.addSpacing(50)
        button_solve = QPushButton("Решить")
        button_solve.setFixedWidth(200)
        line_buttons_layout.addWidget(button_solve)

        button_solve.clicked.connect(self.solve)
        button_clear.clicked.connect(self.clear)

        self.scroll_area_simplex_tables = QScrollArea()
        self.scroll_area_simplex_tables.setWidgetResizable(True)
        self.simplex_widget = SimplexWidget()
        self.scroll_area_simplex_tables.setWidget(self.simplex_widget)

    def clear(self):
        self.condition_widget.clear_models()

    def solve(self):
        # пока что просто выводит систему
        print(*self.condition_widget.get_function())
        print(*self.condition_widget.get_limits())

        index_problem_optimization = self.task_parameters.problem_optimization_box.currentIndex()

        if index_problem_optimization == 0:
            method = Method.MINIMIZE
        else:
            method = Method.MAXIMIZE

        type_task = self.task_parameters.method_solve_box.currentIndex()

        if type_task == 0:
            self.scroll_area_simplex_tables.show()


            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())

            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())


            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())
            self.simplex_widget.add_table(self.condition_widget.get_limits())


            print("Метод искуственного базиса")
            result_find_basis = SimplexMethodSolver.solve_artificial_basis_method(self.condition_widget.get_function(),
                                                                                  self.condition_widget.get_limits(),
                                                                                  method)

            if not result_find_basis:
                print("Не получилось подобрать опорный план для задачи")
            else:
                basis = result_find_basis[0]
                simplex_table = result_find_basis[1]
                SimplexMethodSolver.solve_base_simplex_method(simplex_table, basis, method)
        else:
            print("Классический симплекс метод")
            # TODO: добавить диалоговое окно для ввода базиса пользователем
