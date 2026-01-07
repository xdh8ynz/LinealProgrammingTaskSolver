import warnings

from PySide6.QtCore import QItemSelectionModel, Qt, Signal
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import QTextEdit, QWidget, QVBoxLayout, QLabel, QTableView, QToolButton, QStyle

from models_data.simplex_table_model import SimplexTableModel


class SimplexTab(QWidget):
    """
    Виджет решения задачи симплекс методом
    """

    height_table = 200
    large_space = 50
    medium_space = 35
    small_space = 20
    margin_length = 10
    font_size = 22
    height_space = 60

    signal_to_move_prev_basis = Signal()
    signal_to_move_next_basis = Signal(list)
    signal_to_change_enabled_next_button = Signal(bool)
    signal_to_change_enabled_prev_button = Signal(bool)
    signal_to_show_exit_dialog = Signal()

    def __init__(self):
        super().__init__()

        self.__size_task = 0
        self.__size_basis = 0
        self.__select_row = -1
        self.__select_column = -1
        self.task_end = False

        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(self.margin_length, self.margin_length, self.margin_length,
                                            self.margin_length)
        self.main_layout.setSpacing(self.medium_space)

        button_exit = QToolButton()
        button_exit.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserStop)))
        button_exit.setToolTip("Выход")
        self.main_layout.addWidget(button_exit, 0, Qt.AlignmentFlag.AlignRight)
        self.main_layout.addSpacing(self.height_space // 3)
        button_exit.clicked.connect(lambda _: self.signal_to_show_exit_dialog.emit())

        title = QLabel("Симплекс метод")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font_title = QFont()
        font_title.setPixelSize(self.font_size)
        font_title.setBold(True)
        title.setFont(font_title)
        self.main_layout.addWidget(title)
        self.main_layout.addSpacing(self.large_space)
        self.setLayout(self.main_layout)

    def on_button_next_clicked(self):
        """
        Реализует обработку события - нажата кнопка перехода к следующему шагу
        """
        if self.__select_row == -1:
            self.signal_to_move_next_basis.emit([])
        else:
            self.signal_to_move_next_basis.emit([self.__select_row, self.__select_column])

        self.__select_row = -1
        self.__select_column = -1

        if self.task_end:
            self.signal_to_change_enabled_prev_button.emit(False)
        else:
            self.signal_to_change_enabled_prev_button.emit(True)

    def on_table_clicked(self, index):
        """
        Реализует обработку события - нажатия на таблицу
        :param index: индекс в таблице
        """
        row = index.row()
        column = index.column()

        count_widgets = self.main_layout.count() - 1
        last_table = self.main_layout.itemAt(count_widgets).widget()
        if not isinstance(last_table, QTableView):
            return

        model = last_table.model()
        if not isinstance(model, SimplexTableModel):
            return

        position_cell_available = model.get_available_position_cell()
        if [row, column] not in position_cell_available:
            return

        self.remove_highlight_by_index(self.main_layout.count() - 1)
        self.__select_row = row
        self.__select_column = column
        self.highlight_cell(row, column)

    def get_count_table(self):
        """
        Возвращает количество таблиц в виджете
        :return: количества таблиц в виджете
        """
        count_table = 0
        for i in range(self.main_layout.count()):
            if isinstance(self.main_layout.itemAt(i).widget(), QTableView):
                count_table += 1
        return count_table

    def add_table(self, table, basis):
        """
        Добавляет новую таблицу в виджет
        :param table: таблица
        :param basis: базис
        """
        for i in range(self.main_layout.count()):
            widget = self.main_layout.itemAt(i).widget()

            if isinstance(widget, QTableView) and widget is not None:
                warnings.simplefilter("ignore", RuntimeWarning)
                widget.clicked.disconnect()

        self.__size_task = len(table[0]) - 1
        self.__size_basis = len(table)

        simplex_table_model = SimplexTableModel()
        simplex_table_model.set_table(table)
        simplex_table_model.set_basis(basis)
        simpex_table_view = QTableView()
        simpex_table_view.clicked.connect(self.on_table_clicked)
        simpex_table_view.setMinimumHeight(self.height_table)
        simpex_table_view.setModel(simplex_table_model)
        simpex_table_view.setSelectionMode(QTableView.SelectionMode.NoSelection)
        simpex_table_view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.main_layout.addWidget(simpex_table_view, 1)

    def previous_widget_is_answer(self):
        """
        Реализует проверку того, что предыдущий виджет является ответом
        (текстовая метка)
        :return: True, если является, иначе False
        """
        count_widget = self.main_layout.count() - 1
        previous_widget = self.main_layout.itemAt(count_widget - 1).widget()
        return isinstance(previous_widget, QTextEdit) or isinstance(previous_widget, QLabel)

    def remove_last_table(self):
        """
        Реализует удаление последней таблицы в виджете
        :return: False, если таблица не была удалена, иначе True
        """
        self.remove_last_highlight()

        count_widget = self.main_layout.count() - 1

        if count_widget == 2:
            return False

        last_widget = self.main_layout.itemAt(count_widget).widget()

        if self.previous_widget_is_answer():
            self.signal_to_change_enabled_prev_button.emit(False)
            return False

        if isinstance(last_widget, QTableView):
            last_widget.deleteLater()
            self.signal_to_change_enabled_next_button.emit(True)

            last_widget = self.main_layout.itemAt(count_widget - 1).widget()

            if isinstance(last_widget, QTableView):
                last_widget.clicked.connect(self.on_table_clicked)

            return True

        if not isinstance(last_widget, QTextEdit):
            return False

        last_widget.deleteLater()

        last_widget = self.main_layout.itemAt(self.main_layout.count() - 2).widget()

        if isinstance(last_widget, QTableView):
            last_widget.deleteLater()
            self.signal_to_change_enabled_next_button.emit(True)

            last_widget = self.main_layout.itemAt(self.main_layout.count() - 3).widget()
            if isinstance(last_widget, QTableView):
                self.remove_highlight_by_index(self.main_layout.count() - 3)
                last_widget.clicked.connect(self.on_table_clicked)

        return True

    def delete_all_widgets(self):
        """
        Реализует удаление всех виджетов компонента
        """
        for i in range(0, self.main_layout.count()):
            last_widget = self.main_layout.itemAt(i).widget()

            if isinstance(last_widget, QTableView) or isinstance(last_widget, QTextEdit):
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

    def remove_last_highlight(self):
        """
        Убирает подсветку с последней таблицы
        """
        count_widgets = self.main_layout.count() - 2

        if count_widgets < 0:
            return

        self.remove_highlight_by_index(count_widgets)

    def remove_highlight_by_index(self, index):
        """
        Убирает подсветску с таблицы, переданной по индексу
        :param index: индекс таблицы
        """
        last_table = self.main_layout.itemAt(index).widget()

        if not isinstance(last_table, QTableView):
            return

        last_table.clearSelection()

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

        answer = QTextEdit(f"Искуственный базиc: {point_answer}")
        answer.setReadOnly(True)
        answer.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        font.setPixelSize(20)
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

        answer_field = QTextEdit(f"Ответ: {answer_to_task}")
        answer_field.setReadOnly(True)
        answer_field.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        font.setPixelSize(20)
        answer_field.setFont(font)
        self.main_layout.addWidget(answer_field)
        self.signal_to_change_enabled_next_button.emit(False)
        self.task_end = True

    def add_report(self, report):
        """
        Добавляет сообщение для пользователя
        :param report: сообщение (ошибка)
        """
        answer = QTextEdit(report)
        answer.setReadOnly(True)
        answer.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        font.setPixelSize(20)
        answer.setFont(font)
        self.main_layout.addWidget(answer)

        self.signal_to_change_enabled_next_button.emit(False)

        if report == "Функция неограничена" or report == "Система несовместна":
            self.task_end = True
            self.signal_to_change_enabled_prev_button.emit(False)
