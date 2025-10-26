from enum import Enum


class Method(Enum):
    """
    Возможные методы решения исходной задачи: максимизировать или минимизировать целевую функцию
    """
    MINIMIZE = 0,
    MAXIMIZE = 1

