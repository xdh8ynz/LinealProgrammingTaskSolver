from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout


class StepByStepDialog(QDialog):

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        title = QLabel("Введите индекс переменной, которая войдет в базис. Если ничего не ввести, она выберется автоматически")
        title.setWordWrap(True)
        main_layout.addWidget(title)

        self.base_input = QLineEdit()
        self.base_input.textChanged.connect(self.on_line_text_changed)
        main_layout.addWidget(self.base_input)

        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)
        self.button_ok = QPushButton("Вперед")
        self.button_ok.setEnabled(False)
        button_layout.addWidget(self.button_ok)
        button_cancel = QPushButton("Отменить")
        button_layout.addWidget(button_cancel)

        button_cancel.clicked.connect(self.on_button_cancel_clicked)
        self.button_ok.clicked.connect(self.on_button_ok_clicked)

    def clear_line(self):


        self.base_input.clear()

    def on_line_text_changed(self, text):


        self.button_ok.setEnabled(True)


    def on_button_cancel_clicked(self):
        self.close()

    def on_button_ok_clicked(self):
        self.close()
