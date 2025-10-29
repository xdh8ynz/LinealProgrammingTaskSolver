from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableView, QScrollArea

from simplex_table_model import SimplexTableModel


class SimplexTab(QWidget):
    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout()
        title = QLabel("Симплекс метод")
        self.main_layout.addWidget(title)
        self.setLayout(self.main_layout)


    def add_table(self, table, basis):
        simplex_table_model = SimplexTableModel()
        simplex_table_model.set_table(table)
        simplex_table_model.set_basis(basis)
        simpex_table_view = QTableView()
        simpex_table_view.setMinimumHeight(200)
        simpex_table_view.setModel(simplex_table_model)
        self.main_layout.addWidget(simpex_table_view, 1)

    def delete_all_widgets(self):
        while True:
            count_widgets = self.main_layout.count() - 1

            try:
                last_widget = self.main_layout.takeAt(count_widgets).widget()
            except AttributeError:
                print("Таб с симплекс методом не содержит таблиц")
                break

            if last_widget:
                last_widget.deleteLater()
            else:
                break
