from PySide6.QtCore import QItemSelectionModel, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableView

from simplex_table_model import SimplexTableModel


class SimplexTab(QWidget):
    """
    Виджет решения задачи симплекс методом
    """

    height_table = 200

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        self.main_layout = QVBoxLayout()
        title = QLabel("Симплекс метод")
        self.main_layout.addWidget(title)
        self.setLayout(self.main_layout)

    def add_table(self, table, basis):
        """
        Добавляет новую таблицу в виджет
        :param table: таблица
        :param basis: базис
        """
        simplex_table_model = SimplexTableModel()
        simplex_table_model.set_table(table)
        simplex_table_model.set_basis(basis)
        simpex_table_view = QTableView()
        simpex_table_view.setMinimumHeight(self.height_table)
        simpex_table_view.setModel(simplex_table_model)
        simpex_table_view.setSelectionMode(QTableView.SelectionMode.NoSelection)
        simpex_table_view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.main_layout.addWidget(simpex_table_view, 1)

    def delete_all_widgets(self):
        """
        Реализует удаление всех виджетов компонента
        """
        while True:
            count_widgets = self.main_layout.count() - 1

            if count_widgets < 0:
                break

            last_widget = self.main_layout.takeAt(count_widgets).widget()
            last_widget.deleteLater()

    def highlight_cell(self, row, column):
        """
        Реализует подсветку элемента по строке и столбцу
        :param row: позиция строки
        :param column: позиция столбца
        """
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
        """
        Реализует добавление ответа - опорного плана, полученного в результате искуственного
        метода
        :param point: опорный план
        """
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
        """
        Реализует добавление ответа на решение симплекс-методом
        :param point: точка, соответствующая макс./мин. функции
        :param function: значение функции, соответствующая макс./мин.
        """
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

    def add_report(self, report):
        """
        Добавляет сообщение для пользователя
        :param report: сообщение (ошибка)
        """
        answer = QLabel(report)
        answer.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        answer.setFont(font)
        self.main_layout.addWidget(answer)
