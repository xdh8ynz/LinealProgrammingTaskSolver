from PySide6.QtGui import QFont, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableView, QFrame

from models_data.function_model import FunctionModel
from models_data.limits_model import LimitsModel


class ConditionWidget(QWidget):
    """
    Виджет, предназначенный для отображения и ввода коэффициентов целевой функции и ограничений
    """

    space_small = 25
    space_medium = 30
    function_view_height = 100

    def __init__(self):
        """
        Выполняет инициализацию компонентов виджета
        """
        super().__init__()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        font_task_title = QFont()
        font_task_title.setPixelSize(22)
        font_task_title.setBold(True)

        font_table = QFont()
        font_table.setPixelSize(18)

        layout_function = QVBoxLayout()
        main_layout.addLayout(layout_function)
        label_function = QLabel("Целевая функция")
        label_function.setFont(font_task_title)
        layout_function.addWidget(label_function)
        layout_function.addSpacing(self.space_small)
        function_view = QTableView()
        function_view.setContentsMargins(0, 0, 0, 0)
        function_view.setFixedHeight(self.function_view_height)
        function_view.setFont(font_table)
        layout_function.addWidget(function_view)
        function_view.setFrameShape(QFrame.Shape.NoFrame)
        self.function_model = FunctionModel()
        function_view.setModel(self.function_model)
        layout_function.setContentsMargins(0, 0, 0, 0)

        main_layout.addSpacing(self.space_medium)

        layout_limits = QVBoxLayout()
        layout_limits.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        main_layout.addLayout(layout_limits)
        label_limits = QLabel("Ограничения")
        label_limits.setFont(font_task_title)
        layout_limits.addWidget(label_limits)
        layout_limits.addSpacing(self.space_small)
        limits_view = QTableView()
        layout_limits.addWidget(limits_view)
        limits_view.setFrameShape(QFrame.Shape.NoFrame)
        limits_view.setContentsMargins(0, 0, 0, 0)
        self.limits_model = LimitsModel()
        limits_view.setModel(self.limits_model)
        limits_view.setFont(font_table)
        layout_limits.setContentsMargins(0, 0, 0, 0)

    def clear_models(self):
        """
        Реализует очистку моделей данных целевой функции и ограничений
        """
        self.function_model.clear()
        self.limits_model.clear()

    def get_function(self):
        """
        Возвращает данные целевой функции
        :return: масссив коэффициентов целевой функции
        """
        return self.function_model.get_data()

    def get_limits(self):
        """
        Возвращает данные ограничений
        :return: массив коэффициентов ограничений
        """
        return self.limits_model.get_data()

    def change_count_variables_in_tables(self, count_variables):
        """
        Реализует изменение количества переменных в моделях функции и ограничений
        :param count_variables: количество переменных
        """
        old_count_variables = self.function_model.columnCount() - 1

        if count_variables > old_count_variables:
            self.function_model.insertColumns(self.function_model.columnCount(), count_variables - old_count_variables)
            self.limits_model.insertColumns(self.limits_model.columnCount(), count_variables - old_count_variables)
        elif count_variables < old_count_variables:
            self.function_model.removeColumns(0, old_count_variables - count_variables)
            self.limits_model.removeColumns(0, old_count_variables - count_variables)

    def change_count_limits(self, count_limits):
        """
        Реализует изменение количества ограничений в моделях функции и ограничений
        :param count_limits: количество ограничений
        """
        count_limits_previous = self.limits_model.rowCount()

        if count_limits > count_limits_previous:
            self.limits_model.insertRows(count_limits_previous, count_limits - count_limits_previous)
        elif count_limits < count_limits_previous:
            self.limits_model.removeRows(0, count_limits_previous - count_limits)
