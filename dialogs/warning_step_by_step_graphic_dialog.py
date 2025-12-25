from PySide6.QtWidgets import QDialog, QLabel, QVBoxLayout


class WarningStepByStepGraphicDialog(QDialog):
    """
    Диалог-предупреждение о том, что для графического метода невозможно пошаговое решение
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Предупреждение")
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        title = QLabel("Пошаговое решение недоступно для графического метода."
                       " Вы можете выбрать только автоматический способ")
        self.main_layout.addWidget(title)
