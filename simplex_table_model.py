from fractions import Fraction

from PySide6.QtCore import QAbstractTableModel
from PySide6.QtGui import Qt


class SimplexTableModel(QAbstractTableModel):
    def __init__(self):
        super().__init__()
        self.__data = []

    def set_table(self, table):
        self.__data = table

    def checkIndex(self, index, options=None):
        if (index.row() >= self.rowCount()) or (index.column() >= self.columnCount()):
            return False
        return True

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not self.checkIndex(index):
            return None

        if role == Qt.ItemDataRole.DisplayRole:
            return str(self.__data[index.row()][index.column()])
        elif role == Qt.ItemDataRole.EditRole:
            return self.__data[index.row()][index.column()]

        return None

    def rowCount(self, parent=None):
        return len(self.__data)

    def columnCount(self, parent=None):
        return len(self.__data[0])
