from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableView, QScrollArea

from simplex_table_model import SimplexTableModel


class SimplexWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout()
        title = QLabel("Симплекс метод")
        self.main_layout.addWidget(title)
        self.setLayout(self.main_layout)


    def add_table(self, table):
        simplex_table_model = SimplexTableModel()
        simplex_table_model.set_table(table)
        simpex_table_view = QTableView()
        simpex_table_view.setMinimumHeight(200)
        simpex_table_view.setModel(simplex_table_model)
        self.main_layout.addWidget(simpex_table_view, 1)
