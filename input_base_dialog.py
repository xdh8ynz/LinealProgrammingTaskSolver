from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel


class InputBaseDialog(QDialog):
    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        title = QLabel("Введите индексы переменных, которые войдут в базис: ")
        main_layout.addWidget(title)