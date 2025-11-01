from PySide6.QtCore import QItemSelection, QItemSelectionModel, Qt
from PySide6.QtGui import QPalette, QColor, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableView, QScrollArea

from simplex_table_model import SimplexTableModel


class SimplexTab(QWidget):
    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout()
        title = QLabel("Симплекс метод")
        self.main_layout.addWidget(title)
        self.setLayout(self.main_layout)

    def add_table(self, table, basis):
        simplex_table_model = SimplexTableModel()
        simplex_table_model.set_table(table)
        simplex_table_model.set_basis(basis)
        simpex_table_view = QTableView()
        simpex_table_view.setMinimumHeight(200)
        simpex_table_view.setModel(simplex_table_model)
        simpex_table_view.setSelectionMode(QTableView.SelectionMode.NoSelection)
        simpex_table_view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.main_layout.addWidget(simpex_table_view, 1)

    def delete_all_widgets(self):
        while True:
            count_widgets = self.main_layout.count() - 1

            if count_widgets < 0:
                break

            last_widget = self.main_layout.takeAt(count_widgets).widget()
            last_widget.deleteLater()

    def highlight_cell(self, row, column):
        count_widgets = self.main_layout.count() - 1

        if count_widgets < 0:
            return

        last_table = self.main_layout.itemAt(count_widgets).widget()

        if not isinstance(last_table, QTableView):
            return

        selection_model = last_table.selectionModel()
        model = selection_model.model()
        index = model.index(row, column)
        selection_model.select(index, QItemSelectionModel.SelectionFlag.Select)

    def add_point_that_find_in_artificial_basis(self, point):
        point_answer = "( "
        for i in range(len(point)):
            point_answer += str(point[i]) + " "
        point_answer += ")"

        answer = QLabel(f"Искуственный базиc: {point_answer}")
        answer.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        answer.setFont(font)
        self.main_layout.addWidget(answer)

    def add_answer_on_simplex_method(self, point, function):
        answer_to_task = "f ("
        for i in range(len(point)):
            answer_to_task += str(point[i]) + " "
        answer_to_task += f") = {str(function)}"

        answer_label = QLabel(f"Ответ: {answer_to_task}")
        answer_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        answer_label.setFont(font)
        self.main_layout.addWidget(answer_label)


    def report_about_system_is_incompatible(self):
        answer = QLabel("Исходная система ограничений несовместна")
        answer.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        answer.setFont(font)
        self.main_layout.addWidget(answer)

    def report_about_function_is_unlimited(self):
        answer = QLabel("Функция неограничена")
        answer.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        answer.setFont(font)
        self.main_layout.addWidget(answer)
