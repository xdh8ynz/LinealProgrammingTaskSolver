from fractions import Fraction

from PySide6.QtCore import QAbstractTableModel
from PySide6.QtGui import Qt


class SimplexTableModel(QAbstractTableModel):
    def __init__(self):
        super().__init__()
        self.__table = []
        self.__basis = []

    def set_table(self, table):
        self.__table = table

    def set_basis(self, basis):
        self.__basis = basis

    def checkIndex(self, index, options=None):
        if (index.row() >= self.rowCount()) or (index.column() >= self.columnCount()):
            return False
        return True

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not self.checkIndex(index):
            return None

        if role == Qt.ItemDataRole.DisplayRole:
            return str(self.__table[index.row()][index.column()])
        elif role == Qt.ItemDataRole.EditRole:
            return self.__table[index.row()][index.column()]

        return None

    def rowCount(self, parent=None):
        return len(self.__table)

    def columnCount(self, parent=None):
        return len(self.__table[0])

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None

        if orientation == Qt.Orientation.Horizontal:
            if section == len(self.__table[0]) - 1:
                return "B"
            else:
                return f"x{section + 1}"

        print(self.rowCount())
        if section < self.rowCount() - 1:
            return self.__basis[section] + 1
        else:
            return "f"

        return None

