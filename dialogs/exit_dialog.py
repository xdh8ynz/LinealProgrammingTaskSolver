from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QStyle
from PySide6.QtCore import Signal


class ExitDialog(QDialog):
    """
    Диалог выхода из приложения
    """
    signal_to_close_app = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Выход")
        self.setModal(True)
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        title = QLabel("Вы уверены, что хотите закрыть приложение?")
        self.main_layout.addWidget(title)

        button_layout = QHBoxLayout()
        button_ok = QPushButton("Выйти")
        button_ok.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton)))
        button_layout.addWidget(button_ok)
        button_cancel = QPushButton("Отменить")
        button_cancel.setIcon(QIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogCancelButton)))
        button_layout.addWidget(button_cancel)
        self.main_layout.addLayout(button_layout)

        button_cancel.clicked.connect(self.close)
        button_ok.clicked.connect(self.on_button_ok_clicked)

    def on_button_ok_clicked(self):
        """
        Реализует обработку события - нажатия пользователем на кнопку выхода
        """
        self.signal_to_close_app.emit()
        self.close()
