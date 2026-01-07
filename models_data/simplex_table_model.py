from PySide6.QtCore import QAbstractTableModel
from PySide6.QtGui import Qt, QColor


class SimplexTableModel(QAbstractTableModel):
    """
    Модель, для представления симплекс-таблицы
    """

    def __init__(self):
        """
        Выполняет инициализацию компонента
        """
        super().__init__()
        self.__table = []
        self.__basis = []

    def set_table(self, table):
        """
        Устанавливает отображаемую таблицу
        :param table: симплекс-таблица
        """
        self.__table = table

    def set_basis(self, basis):
        """
        Устанавливает отобржаемый базис
        :param basis: базис
        """
        self.__basis = basis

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

    def get_available_position_cell(self):
        """
        Реализует поиск списка доступных ячеек (позиция - строка столбец)
        :return: список доступых ячеек (позиция - строка столбец)
        """
        positions = []
        for j in range(0, len(self.__table[0]) - 1):
            if j in self.__basis:
                continue
            if self.__table[-1][j] >= 0:
                continue
            elements_with_position_in_row = []
            for i in range(0, len(self.__table) - 1):
                if self.__table[i][-1] >= 0 and self.__table[i][j] > 0:
                    ratio = self.__table[i][-1] / self.__table[i][j]
                    elements_with_position_in_row.append([ratio, i])
            elements_with_position_in_row = sorted(elements_with_position_in_row,
                                                   key=lambda element_with_position: element_with_position[0])
            if elements_with_position_in_row:
                for k in range(0, len(elements_with_position_in_row)):
                    if elements_with_position_in_row[k][0] == elements_with_position_in_row[0][0]:
                        positions.append([elements_with_position_in_row[k][1], j])

        return positions

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        """
        Возвращает данные, содержащиеся в модели по переданному индексу
        :param index: индекс модели
        :param role: роль (отображение или редактирование)
        :return: коэффициент в симплекс-таблице
        """
        if not self.checkIndex(index):
            return None

        if role == Qt.ItemDataRole.DisplayRole:
            return str(self.__table[index.row()][index.column()])
        elif role == Qt.ItemDataRole.EditRole:
            return self.__table[index.row()][index.column()]
        elif role == Qt.ItemDataRole.BackgroundRole:
            position_available_cell = self.get_available_position_cell()
            row = index.row()
            column = index.column()
            if [row, column] in position_available_cell:
                return QColor("#FFD700")
            else:
                return QColor("#FFFFFF")

        return None

    def rowCount(self, parent=None):
        """
        Возвращает количество строк в таблице
        :param parent: None
        :return: количество строк в таблице
        """
        return len(self.__table)

    def columnCount(self, parent=None):
        """
        Возвращает количество столбцов в таблице
        :param parent: None
        :return: количество столбцов в таблице
        """
        return len(self.__table[0])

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
            if section == len(self.__table[0]) - 1:
                return "B"
            else:
                return f"x{section + 1}"

        if section < self.rowCount() - 1:
            return f"x{self.__basis[section] + 1}"
        else:
            return "f"
