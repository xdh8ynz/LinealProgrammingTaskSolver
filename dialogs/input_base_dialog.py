from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout


class InputBaseDialog(QDialog):
    """
    Диалог, предназначенный для ввода базиса
    """
    basis_is_selected = Signal(list)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ввод базиса")

        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        self.__count_variables_in_basis = 3
        self.__count_variables_in_task = 3

        title = QLabel("Выберите индексы переменных, начиная с 1, через пробел, которые войдут в базис: ")
        main_layout.addWidget(title)

        self.base_input = QLineEdit()
        self.base_input.textChanged.connect(self.on_line_basis_text_changed)
        main_layout.addWidget(self.base_input)

        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)
        self.button_ok = QPushButton("Решать")
        self.button_ok.setEnabled(False)
        button_layout.addWidget(self.button_ok)
        button_cancel = QPushButton("Отменить")
        button_layout.addWidget(button_cancel)

        button_cancel.clicked.connect(self.on_button_cancel_clicked)
        self.button_ok.clicked.connect(self.on_button_ok_clicked)

    def change_enable_solve_button(self, is_enable):
        """
        Реализует изменение доступности нажатия кнопки "Решить"
        :param is_enable: True, если кнопка "Решить" должна быть доступна,
        иначе False
        """
        self.button_ok.setEnabled(is_enable)

    def clear_basis_line(self):
        """
        Реализует очистку поля, предназначенного для ввода базиса
        :return:
        """
        self.base_input.clear()

    def on_line_basis_text_changed(self, text):
        """
        Реализует обработку события ввода базиса
        :param text: базис
        """
        try:
            basis = [int(x) - 1 for x in text.split()]
        except ValueError:
            self.button_ok.setEnabled(False)
            return

        if not basis:
            return

        if len(set(basis)) != self.__count_variables_in_basis:
            self.button_ok.setEnabled(False)
            return

        if max(basis) >= self.__count_variables_in_task:
            self.button_ok.setEnabled(False)
            return

        if len([x for x in basis if x < 0]) > 0:
            self.button_ok.setEnabled(False)
            return

        self.button_ok.setEnabled(True)

    def update_count_variables_in_basis(self, count_variables_in_basis):
        """
        Реализует обновление количества переменных, которые должны входить в базис
        :param count_variables_in_basis: количество переменных в базисе
        """
        self.__count_variables_in_basis = count_variables_in_basis

    def update_count_variables_in_task(self, count_variables_in_task):
        """
        Реализует обновление количества переменных в задаче
        :param count_variables_in_task: количество переменных в задаче
        """
        self.__count_variables_in_task = count_variables_in_task

    def on_button_cancel_clicked(self):
        """
        Реализует обработку нажатия кнопки отмены (закрытие диалога)
        """
        self.close()

    def on_button_ok_clicked(self):
        """
        Реализует обработку нажатия кнопки решения (уведомляет о получении базиса)
        :return:
        """
        basis = [int(x) - 1 for x in self.base_input.text().split()]
        self.basis_is_selected.emit(basis)
        self.close()
