import copy

from gauss_method import GaussMethod


def print_matrix(matrix):
    """
    Реализует вывод матрицы в консоль
    :param matrix: матрица
    """
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            print(matrix[i][j], sep=" ", end=" ")
        print()


def get_rang_matrix(matrix):
    """
    Возвращает ранг матрицы и позицию нулевых строк, образовавшихся
    в результате прямого метода Гаусса
    :param matrix: матрица
    """
    copy_matrix = copy.deepcopy(matrix)
    GaussMethod.implement_straight_stoke(copy_matrix)
    rang = 0
    pos_zero_row = []
    for i in range(len(copy_matrix)):
        is_only_zero_row = True
        for j in range(len(copy_matrix[i])):
            if copy_matrix[i][j] != 0:
                is_only_zero_row = False
                break
        if not is_only_zero_row:
            rang += 1
        else:
            pos_zero_row.append(i)

    print_matrix(copy_matrix)
    return [rang, pos_zero_row]
