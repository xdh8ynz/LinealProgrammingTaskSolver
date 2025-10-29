import copy
from fractions import Fraction

from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex


class LimitsModel(QAbstractTableModel):
    def __init__(self):
        super().__init__()
        self.__data = [[Fraction(0, 1) for _ in range(4)] for i in range(3)]

    def clear(self):
        self.beginResetModel()
        for j in range(0, len(self.__data[0])):
            self.__data[0][j] = Fraction(0, 1)
        self.endResetModel()

    def get_data(self):
        return copy.deepcopy(self.__data)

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

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        if not self.checkIndex(index):
            return False

        try:
            fraction = Fraction(value)
        except ValueError as error:
            # TODO: добавить диалоговое окно
            print(f"Введены некорректные данные: {error}")
            return False

        if role == Qt.ItemDataRole.EditRole:
            self.__data[index.row()][index.column()] = fraction
            return True

        return False

    def rowCount(self, parent=None):
        return len(self.__data)

    def columnCount(self, parent=None):
        return len(self.__data[0])

    def insertRows(self, row, count, parent=QModelIndex()):
        if row < 0 or count < 1:
            return False

        self.beginInsertRows(parent, row, row + count - 1)
        for i in range(row, row + count):
            line = []
            for j in range(self.columnCount()):
                line.append(Fraction(0, 1))
            self.__data.append(line)
        self.endInsertRows()

        return True

    def removeRows(self, row, count, parent=QModelIndex()):
        if row < 0 or count < 1:
            return False

        self.beginRemoveRows(parent, row, row + count - 1)
        del self.__data[row: row + count]
        print(len(self.__data))
        self.endRemoveRows()

        return True

    def insertColumns(self, column, count, parent=QModelIndex()):
        if column < 0 or count < 1:
            return False

        self.beginInsertColumns(parent, column, column + count - 1)

        for i in range(0, self.rowCount()):
            for j in range(count):
                self.__data[i].append(Fraction(0, 1))

        self.endInsertColumns()
        return True

    def removeColumns(self, column, count, parent=QModelIndex()):
        if column < 0 or count < 1:
            return False

        self.beginRemoveColumns(parent, column, column + count - 1)
        for i in range(0, self.rowCount()):
            del self.__data[i][column: column + count]
        self.endRemoveColumns()

        return True

    def clear(self):
        self.beginResetModel()

        for i in range(0, self.rowCount()):
            for j in range(0, self.columnCount()):
                self.__data[i][j] = Fraction(0, 1)

        self.endResetModel()

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None

        if orientation == Qt.Orientation.Horizontal:
            if section == len(self.__data[0]) - 1:
                return "B"
            else:
                return f"x{section + 1}"

        if orientation == Qt.Orientation.Vertical:
            return []

        return None

    def flags(self, index):
        if not index.isValid():
            return Qt.ItemFlag.ItemIsEnabled
        return super().flags(index) | Qt.ItemFlag.ItemIsEditable
