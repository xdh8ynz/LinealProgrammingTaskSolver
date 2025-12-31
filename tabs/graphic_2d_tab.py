import copy
import itertools

from PySide6.QtCore import Signal
from PySide6.QtGui import QFont, Qt, QIcon
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QToolButton, QStyle
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt import NavigationToolbar2QT
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg


class GraphicTab2D(QWidget):
    """
    Таб - решение задачи графическим 2D способом
    """
    font_size = 22
    margin_length = 10
    free_coord = 100
    height_space = 100
    space_under_exit_button = 60
    map_size = 66
    medium_space = 35

    signal_to_show_exit_dialog = Signal()

    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        self.limits = []
        self.function = []
        self.basis = []
        self.peaks = []
        self.points = []
        self.classic_answer = []
        self.integer_answer = []

        button_exit = QToolButton()
        button_exit.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserStop)))
        button_exit.setToolTip("Выход")
        self.main_layout.addWidget(button_exit, 0, Qt.AlignmentFlag.AlignRight)
        self.main_layout.addSpacing(self.space_under_exit_button // 3)
        button_exit.clicked.connect(lambda _: self.signal_to_show_exit_dialog.emit())

        title = QTextEdit("Графический двумерный метод")
        title.setReadOnly(True)
        self.main_layout.addWidget(title)

        self.plot, self.area = plt.subplots(figsize=(12, 9))
        self.canvas = FigureCanvasQTAgg(self.plot)
        self.area.grid(True, linestyle='--', alpha=0.7)
        self.navigation_tab = NavigationToolbar2QT(canvas=self.canvas)
        self.main_layout.addWidget(self.navigation_tab)
        self.main_layout.addWidget(self.canvas)

    def clear(self):
        """
        Реализует очищение содержимого таба
        """
        for i in range(self.main_layout.count()):
            last_widget = self.main_layout.itemAt(i).widget()
            if last_widget is not None:
                last_widget.deleteLater()

        try:
            self.canvas.deleteLater()
            self.navigation_tab.deleteLater()
        except RuntimeError:
            return

    def add_exit_button(self):
        """
        Реализует добавление кнопки выхода из приложения
        """
        button_exit = QToolButton()
        button_exit.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserStop)))
        button_exit.setToolTip("Выход")
        self.main_layout.addWidget(button_exit, 0, Qt.AlignmentFlag.AlignRight)
        button_exit.clicked.connect(lambda _: self.signal_to_show_exit_dialog.emit())

    def add_title(self):
        """
        Реализует добавление заголовка для таба
        """
        title = QLabel("Графический 2D метод")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        font.setPixelSize(self.font_size)
        title.setFont(font)
        self.main_layout.addWidget(title)

    def get_points(self, limit):
        """
        Возвращает точки для отрисовки
        :param limit: список ограничения
        :return: точки для отрисовки
        """
        if len(limit) == 2:
            return [limit[1] / limit[0], [0]]

        a, b, c = limit[0], limit[1], limit[2]

        if a == 0 and b == 0:
            return [[], []]

        if a == 0 and b != 0:
            x = [0, self.free_coord]
            y = [c / b, c / b]
            return [x, y]

        if a != 0 and b == 0:
            x = [c / a, c / a]
            y = [0, self.free_coord]
            return [x, y]

        if a != 0 and b != 0:
            x = [0, self.free_coord]
            y = [c / b, (c - self.free_coord * a) / b]
            return [x, y]

        return [[], []]

    def paint_lines(self):
        """
        Реализует отрисовку прямых
        """
        limit_for_lines = copy.deepcopy(self.limits)

        if len(self.limits[0]) == 3:
            self.area.arrow(0, 0, self.free_coord, 0, head_width=self.free_coord / self.map_size,
                            head_length=self.free_coord / self.map_size,
                            fc="#006400", ec="#006400")
            self.area.arrow(0, 0, 0, self.free_coord, head_width=self.free_coord / self.map_size,
                            head_length=self.free_coord
                                        / self.map_size, fc="#006400",
                            ec="#006400")
        elif len(self.limits[1]) == 2:
            self.area.arrow(0, 0, self.free_coord, 0, head_width=self.free_coord / self.map_size,
                            head_length=self.free_coord / self.map_size,
                            fc="#006400", ec="#006400")

        for i in range(len(self.limits)):
            x, y = self.get_points(limit_for_lines[i])
            self.area.plot(x, y)

    def paint_points(self):
        """
        Реализует отрисовку вершин
        """
        for point in self.peaks:
            self.area.scatter(point[0], point[1], marker='o')

    def paint_polygon(self):
        """
        Закрашивает область-многоугольник
        """
        x = [float(point[0]) for point in self.peaks]
        y = [float(point[1]) for point in self.peaks]

        self.area.fill(x, y, color="#70ff75")

        for perm in itertools.permutations(self.peaks):
            x = [float(point[0]) for point in perm]
            y = [float(point[1]) for point in perm]

            self.area.fill(x, y, color="#70ff75")

    def add_answer(self):
        """
        Добавляет ответ на классическую задачу
        """
        point = self.classic_answer[0]
        function = self.classic_answer[1]

        answer_to_task = "f ("
        for i in range(len(point)):
            answer_to_task += str(point[i]) + " "
        answer_to_task += f") = {str(function)}"

        answer_field = QTextEdit(f"Ответ: {answer_to_task}")
        font = QFont()
        font.setBold(True)
        font.setPixelSize(self.font_size)
        answer_field.setFont(font)
        answer_field.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        answer_field.setReadOnly(True)

        self.main_layout.addWidget(answer_field)

    def add_integer_answer(self):
        """
        Добавляет ответ на целочисленную задачу
        """
        if len(self.integer_answer) != 2:
            report = "Нет решения целочисленной задачи"
            print(report)
            self.add_report(report)
            return

        if not self.integer_answer[0] or not self.integer_answer[1]:
            report = "Нет решения целочисленной задачи"
            print(report)
            self.add_report(report)
            return

        point = self.integer_answer[0]
        function = self.integer_answer[1]

        answer_to_task = "f ("
        for i in range(len(point)):
            answer_to_task += str(point[i]) + " "
        answer_to_task += f") = {str(function)}"

        answer_field = QTextEdit(f"Ответ на целочисленную задачу: {answer_to_task}")
        font = QFont()
        font.setBold(True)
        font.setPixelSize(self.font_size)
        answer_field.setFont(font)
        answer_field.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        answer_field.setReadOnly(True)

        self.main_layout.addWidget(answer_field)

    def add_report(self, report):
        """
        Добавляет отчет
        :param report: отчет
        """
        label_report = QLabel(report)
        label_report.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        font.setPixelSize(self.font_size)
        label_report.setFont(font)
        self.main_layout.addWidget(label_report)

    def paint_graph(self):
        """
        Реализует построение 2D графика
        """

        self.plot, self.area = plt.subplots(figsize=(12, 8))
        self.area.set_xlabel("x" + str(self.basis[0] + 1))

        if len(self.basis) == 2:
            self.area.set_ylabel("x" + str(self.basis[1] + 1))

        self.area.grid(True, linestyle='--', alpha=0.7)
        self.canvas = FigureCanvasQTAgg(self.plot)
        self.navigation_tab = NavigationToolbar2QT(canvas=self.canvas)

        self.main_layout.addWidget(self.navigation_tab)
        self.main_layout.addWidget(self.canvas)

        self.paint_lines()
        self.paint_points()
        self.paint_polygon()
        self.add_answer()
        self.add_integer_answer()
