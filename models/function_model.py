import copy
from fractions import Fraction

from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex


class FunctionModel(QAbstractTableModel):
    """
    Модель целевой функции
    """

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        self.__data = [[Fraction(0, 1) for _ in range(4)]]

    def update_data(self, data):
        """
        Реализует обновление данных модели
        :param data: массив коэффициентов целевой функции
        """
        self.beginResetModel()
        self.__data = [data]
        self.endResetModel()

    def clear(self):
        """
        Реализует очистку содержимого модели
        """
        self.beginResetModel()
        for j in range(0, len(self.__data[0])):
            self.__data[0][j] = Fraction(0, 1)
        self.endResetModel()

    def get_data(self):
        """
        Возвращает копию массива коэффициентов целевой функции
        :return: копия массива коэффициентов целевой функции
        """
        return copy.deepcopy(self.__data[0])

    def checkIndex(self, index, options=None):
        """
        Реализует проверку индекса модели
        :param index: индекс модели
        :param options: None
        :return: True, если индекс корректен, иначе False
        """
        if (index.row() >= self.rowCount()) or (index.column() >= self.columnCount()):
            return False
        return True

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        """
        Возвращает данные, содержащиеся в модели по переданному индексу
        :param index: индекс модели
        :param role: роль (отображение или редактирование)
        :return: коэффициент целевой функции
        """
        if not self.checkIndex(index):
            return None

        if role == Qt.ItemDataRole.DisplayRole:
            return str(self.__data[index.row()][index.column()])
        elif role == Qt.ItemDataRole.EditRole:
            return self.__data[index.row()][index.column()]

        return None

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        """
        Устанавливает новое значение в модель по переданному индексу
        :param index: индекс модели
        :param value: значение (коэффициент целевой функции)
        :param role: роль (отображение / редактирование)
        :return: True, если удалось обновить данные, иначе False
        """
        if not self.checkIndex(index):
            return False

        try:
            fraction = Fraction(value)
        except ValueError as error:
            print(f"Введены некорректные данные: {error}")
            return False

        if role == Qt.ItemDataRole.EditRole:
            self.__data[index.row()][index.column()] = fraction
            return True

        return False

    def rowCount(self, parent=None):
        """
        Возвращает количество строк в таблице
        :param parent: None
        :return: количество строк в таблице
        """
        return len(self.__data)

    def columnCount(self, parent=None):
        """
        Возвращает количество столбцов в таблице
        :param parent: None
        :return: количество столбцов в таблице
        """
        return len(self.__data[0])

    def insertRows(self, row, count, parent=QModelIndex()):
        """
        Реализует вставку новых строк в таблицу (в конец)
        :param row: индекс строки, с которой начнется вставка новых
        :param count: количество новых строк
        :param parent: QModelIndex()
        :return: True, если удалось вставить новые строки, иначе False
        """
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
        """
        Реализует удаление строк таблицы
        :param row: индекс строки, с которых начнется удаление
        :param count: количество строк таблицы
        :param parent: QModelIndex()
        :return: True, если удалось удалить строки, иначе False
        """
        if row < 0 or count < 1:
            return False

        self.beginRemoveRows(parent, row, row + count - 1)
        del self.__data[row: row + count]
        self.endRemoveRows()

        return True

    def removeColumns(self, column, count, parent=QModelIndex()):
        """
        Реализует удаление столбцов в таблице
        :param column: индекс столбца, с которого начнется удаление
        :param count: количество столбцов, которые будут удалены
        :param parent: QModelInex()
        :return: True, если удалось удалить столбцы, иначе False
        """
        if column < 0 or count < 1:
            return False

        self.beginRemoveColumns(parent, column, column + count - 1)
        for i in range(0, self.rowCount()):
            del self.__data[i][column: column + count]
        self.endRemoveColumns()

        return True

    def insertColumns(self, column, count, parent=QModelIndex()):
        """
        Реализует вставку столбцов в таблицу (добавляет в конец строк)
        :param column: индекс столбца, с которого начнется вставка
        :param count: количество столбцов, которые нужно добавить
        :param parent: QModelIndex()
        :return: True, если удалось вставить столбцы, иначе False
        """
        if column < 0 or count < 1:
            return False

        self.beginInsertColumns(parent, column, column + count - 1)

        for i in range(0, self.rowCount()):
            for j in range(count):
                self.__data[i].append(Fraction(0, 1))

        self.endInsertColumns()
        return True

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        """
        Возвращает элемент заголовка в зависимости от ориентации и позиции
        :param section: индекс в заголовке
        :param orientation: ориентация (горизонтальная / вертикальная)
        :param role: роль (отображение / редактирование)
        :return: элемент заголовка
        """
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
        """
        Возвращает флаги, необходимые для возможности редактирования ячеек таблицы
        :param index: индекс в модели
        :return: значение флагов, доступых по индексу
        """
        if not index.isValid():
            return Qt.ItemFlag.ItemIsEnabled
        return super().flags(index) | Qt.ItemFlag.ItemIsEditable
