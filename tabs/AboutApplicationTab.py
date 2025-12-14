from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout

from backend.supporting_functions import Helper


class AboutApplicationTab(QWidget):
    """
    Компонент, реализующий страницу о приложении
    """
    font_title = 22
    data_width = 900
    size_margin = 10

    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(self.size_margin, self.size_margin, self.size_margin, self.size_margin)

        title = QLabel("О приложении")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = QFont()
        font.setBold(True)
        font.setPixelSize(self.font_title)
        title.setFont(font)
        self.main_layout.addWidget(title)

        about_application_label = QLabel(Helper.get_about_application_data())
        about_application_label.setContentsMargins(self.size_margin, self.size_margin, self.size_margin,
                                                   self.size_margin)
        self.main_layout.addWidget(about_application_label)

        self.setLayout(self.main_layout)
