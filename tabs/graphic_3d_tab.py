import matplotlib.pyplot as plt
import numpy
from PySide6.QtCore import Signal
from PySide6.QtGui import QIcon, Qt, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QToolButton, QStyle, QTextEdit, QLabel
from matplotlib.backends.backend_qt import NavigationToolbar2QT
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from mpl_toolkits.mplot3d import Axes3D


class GraphicTab3D(QWidget):
    """
    Таб - решение задачи графическим 3D способом
    """
    space_under_exit_button = 60
    font_size = 22
    max_free_coord = 100
    transparency = 0.8

    signal_to_show_exit_dialog = Signal()

    def __init__(self):
        super().__init__()

        self.function = []
        self.limits = []
        self.basis = []
        self.peaks = []
        self.classic_answer = []
        self.integer_answer = []

        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        self.font_title = QFont()
        self.font_title.setBold(True)
        self.font_title.setPixelSize(self.font_size)

        self.fig, self.ax = plt.subplots(subplot_kw={'projection': '3d'}, figsize=(24, 16))
        self.canvas = FigureCanvasQTAgg(self.fig)
        self.navigation_tab = NavigationToolbar2QT(canvas=self.canvas)

    def add_title(self):
        """
        Реализует добавление заголовка для таба
        """
        title = QLabel("Графический 3D метод")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setFont(self.font_title)
        self.main_layout.addWidget(title)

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

    def add_exit_button(self):
        """
        Реализует добавление кнопки выхода из приложения
        """
        button_exit = QToolButton()
        button_exit.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserStop)))
        button_exit.setToolTip("Выход")
        self.main_layout.addWidget(button_exit, 0, Qt.AlignmentFlag.AlignRight)
        button_exit.clicked.connect(lambda _: self.signal_to_show_exit_dialog.emit())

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

    def paint_plane(self, limit, color):
        """
        Реализует добавление плоскостей на график по переданному ограничению
        :param limit: ограничение
        :param color: цвет
        """
        if len(limit) != 4:
            return

        if not isinstance(self.ax, Axes3D):
            return

        a = float(limit[0])
        b = float(limit[1])
        c = float(limit[2])
        d = float(limit[3])

        if a == 0 and b == 0 and c == 0:
            return

        if a != 0 and b == 0 and c == 0:
            y = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            z = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            y_grid, z_grid = numpy.meshgrid(y, z)
            x_grid = numpy.full_like(y_grid, d / a)

            self.ax.plot_surface(x_grid, y_grid, z_grid, alpha=self.transparency, cmap=color)
            return

        if a == 0 and b != 0 and c == 0:
            x = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            z = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            x_grid, z_grid = numpy.meshgrid(x, z)
            y_grid = numpy.full_like(x_grid, d / b)
            self.ax.plot_surface(x_grid, y_grid, z_grid, alpha=self.transparency, cmap=color)
            return

        if a == 0 and b == 0 and c != 0:
            x = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            y = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            x_grid, y_grid = numpy.meshgrid(x, y)
            z_grid = numpy.full_like(y_grid, d / c)
            self.ax.plot_surface(x_grid, y_grid, z_grid, alpha=self.transparency, cmap=color)
            return

        if a != 0 and b != 0 and c == 0:
            x = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            z = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            x_grid, z_grid = numpy.meshgrid(x, z)
            y_grid = (d - x_grid * a) / b
            self.ax.plot_surface(x_grid, y_grid, z_grid, alpha=self.transparency, cmap=color)
            return

        if a != 0 and b == 0 and c != 0:
            x = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            y = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            x_grid, y_grid = numpy.meshgrid(x, y)
            z_grid = (d - x_grid * a) / c
            self.ax.plot_surface(x_grid, y_grid, z_grid, alpha=self.transparency, cmap=color)
            return

        if a == 0 and b != 0 and c != 0:
            x = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            y = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            x_grid, y_grid = numpy.meshgrid(x, y)
            z_grid = (d - b * y_grid) / c
            self.ax.plot_surface(x_grid, y_grid, z_grid, alpha=self.transparency, cmap=color)
            return

        if a != 0 and b != 0 and c != 0:
            x = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            y = numpy.linspace(-self.max_free_coord, self.max_free_coord, 100)
            x_grid, y_grid = numpy.meshgrid(x, y)
            z_grid = (d - a * x_grid - b * y_grid) / c
            self.ax.plot_surface(x_grid, y_grid, z_grid, alpha=self.transparency, cmap=color)
            return

    @staticmethod
    def get_color(position):
        """
        Возвращает цвет по позиции
        :param position: позиция
        :return: название цвета
        """
        colors = ['summer', 'autumn', 'hot', 'winter', 'spring', 'pink', 'cool', 'Wistia', 'copper', 'gist_heat',
                  'binary', 'gist_yarg', 'gist_gray', 'copper', 'gray', 'bone']

        if position >= len(colors):
            return 'summer'

        return colors[position]

    def paint_planes(self):
        """
        Реализует отрисовку плоскостей для всех ограничений
        """
        for i in range(len(self.limits)):
            self.paint_plane(self.limits[i], self.get_color(i))

    def paint_asix(self):
        """
        Реализует добавление названий осей
        """
        if len(self.basis) != 3:
            return

        if not isinstance(self.ax, Axes3D):
            return

        self.ax.set_xlabel("x" + str(self.basis[0] + 1))
        self.ax.set_ylabel("x" + str(self.basis[1] + 1))
        self.ax.set_zlabel("x" + str(self.basis[2] + 1))

    def paint_graph(self):
        """
        Реализует построение 3D графика
        """

        self.fig, self.ax = plt.subplots(subplot_kw={'projection': '3d'}, figsize=(24, 16))
        self.canvas = FigureCanvasQTAgg(self.fig)
        self.navigation_tab = NavigationToolbar2QT(canvas=self.canvas)
        self.main_layout.addWidget(self.navigation_tab)
        self.main_layout.addWidget(self.canvas)

        self.paint_asix()
        self.paint_planes()
        self.add_answer()
        self.add_integer_answer()
