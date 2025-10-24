import copy
from enum import Enum
from fractions import Fraction

from supporting_functions import get_rang_matrix


class Method(Enum):
    MINIMIZE = 0,
    MAXIMIZE = 1


def print_simplex_table(table):
    print("===")
    for i in range(len(table)):
        if i >= len(table):
            continue
        for j in range(len(table[i])):
            print(table[i][j], sep="        ", end="        ")
        print()


def print_answer(basis, simplex_table, method):
    point = [0 for _ in range(len(simplex_table[0]) - 1)]
    for i in range(len(simplex_table) - 1):
        if i < len(basis):
            point[basis[i]] = simplex_table[i][-1]

    for i in range(len(point)):
        print(f"x{i + 1} = {point[i]}")

    if method == Method.MAXIMIZE:
        print(f"f = {simplex_table[-1][-1]}")
    else:
        print(f"f = {-1 * simplex_table[-1][-1]}")


def go_to_base(basis, simplex_table):
    copy_simplex_table = copy.deepcopy(simplex_table)
    print("Переход к базису", basis)

    used_i = []
    for basis_j in basis:
        basis_i = -1

        if basis_j >= len(copy_simplex_table[0]):
            continue

        for i in range(len(copy_simplex_table) - 1):
            if i not in used_i and copy_simplex_table[i][basis_j] != 0:
                # нашли опорный элемент
                used_i.append(i)
                basis_i = i
                break

        if basis_i == -1:
            print("Не удалось привести к новому базису")
            return []

        # делим все элементы в строке на него
        pivot = copy_simplex_table[basis_i][basis_j]

        for j in range(len(copy_simplex_table[0])):
            copy_simplex_table[basis_i][j] = copy_simplex_table[basis_i][j] / pivot

        # вычитаем эту строку из всех строк
        for prev_row in range(0, basis_i):
            pivot = copy_simplex_table[prev_row][basis_j] / copy_simplex_table[basis_i][basis_j]
            for j in range(0, len(copy_simplex_table[0])):
                copy_simplex_table[prev_row][j] = copy_simplex_table[prev_row][j] - pivot * copy_simplex_table[basis_i][
                    j]

        for next_row in range(basis_i + 1, len(copy_simplex_table)):
            coef = copy_simplex_table[next_row][basis_j] / copy_simplex_table[basis_i][basis_j]
            for j in range(0, len(copy_simplex_table[0])):
                copy_simplex_table[next_row][j] = copy_simplex_table[next_row][j] - coef * copy_simplex_table[basis_i][
                    j]

    return copy_simplex_table

def check_basis_after_change(simplex_table, current_basis):
    basis = []
    for i in range(0, len(simplex_table) - 1):
        for j in range(0, len(simplex_table[i]) - 1):
            if simplex_table[i][j] == 1:
                # проверяем что все переменные в столбце == 0
                is_only_zero_column = True

                for prev_row in range(0, i):
                    if simplex_table[prev_row][j] != 0:
                        is_only_zero_column = False

                for next_row in range(i+1, len(simplex_table)):
                    if simplex_table[next_row][j] != 0:
                        is_only_zero_column = False

                if is_only_zero_column and j in current_basis:
                    basis.append(j)
    return basis

def interactive_simplex_method(simplex_table):
    while True:
        basis = [int(x) - 1 for x in input("Введите базис: ").split()]
        copy_simplex_table = copy.deepcopy(simplex_table)
        copy_simplex_table = go_to_base(basis, copy_simplex_table)
        real_basis = check_basis_after_change(simplex_table, basis)
        basis = real_basis

        if copy_simplex_table == []:
            return

        print_simplex_table(copy_simplex_table)


def move_simplex_method(basis, simplex_table, used_basis):
    # проверяем, есть ли отрицательные коэффициенты в свободных членах
    print("Базис", basis)

    print_simplex_table(simplex_table)

    for i in range(0, len(simplex_table) - 1):
        if simplex_table[i][-1] < 0:

            print("В ходе решения получился отрицательный свободный член. Возможно, подобран неверный базис")
            return []


    # проверяем, есть ли отрицательный член в функции
    pos_negative_variables = []
    for i in range(0, len(simplex_table[-1]) - 1):
        if simplex_table[-1][i] < 0:
            pos_negative_variables.append(i)
            break

    if not pos_negative_variables:
        # симплекс метод закончен
        return [True]

    # для всех отрицательных столбцов пересчитываем позицию которая войдет в базис
    negative_columns_with_in_basis = []
    for j in range(len(simplex_table[-1]) - 1):
        if simplex_table[-1][j] < 0:
            ratio = []
            for i in range(0, len(simplex_table) - 1):
                if simplex_table[i][j] > 0 and simplex_table[i][-1] >= 0:
                    ratio.append(simplex_table[i][-1] / simplex_table[i][j])

            ratio = sorted(ratio)

            if not ratio:
                continue

            out_basis = -1
            for i in range(0, len(simplex_table) - 1):
                if simplex_table[i][j] == 0:
                    continue

                current_ratio = simplex_table[i][-1] / simplex_table[i][j]
                if current_ratio == ratio[0]:
                    tmp_basis = copy.deepcopy(basis)
                    tmp_basis[i] = j
                    basis_is_used = False
                    for used_later_basis in used_basis:
                        if sorted(used_later_basis) == sorted(tmp_basis):
                            basis_is_used = True
                            break

                    if not basis_is_used:
                        out_basis = i

            if out_basis != -1:
                negative_columns_with_in_basis.append([j, out_basis, simplex_table[-1][j]])

    if not negative_columns_with_in_basis:
        print("Не осталось отрицательных столбцов, которых раньше не было в базисе")
        return []

    negative_columns_with_in_basis = sorted(negative_columns_with_in_basis, key = lambda x: x[2])

    # выбираем из него
    in_basis = negative_columns_with_in_basis[0][0]
    out_basis = negative_columns_with_in_basis[0][1]

    basis[out_basis] = in_basis
    copy_simplex_table = go_to_base(basis, simplex_table)

    if copy_simplex_table == []:
        return []

    real_basis = check_basis_after_change(copy_simplex_table, basis)
    basis = real_basis

    return [False, basis, copy_simplex_table]


def solve_base_simplex_method(simplex_table, basis, method):
    is_end = True
    used_basis = []
    for i in range(1, 20):
        print("Шаг симплекс метода", i)
        result_move = move_simplex_method(basis, simplex_table, used_basis)

        if result_move == []:
            print("Функция неограничена")
            return

        if result_move[0]:
            # метод закончке
            print("Базис подобран")
            print(*basis)
            is_end = True
            break


        basis = result_move[1]
        copy_basis = copy.deepcopy(basis)
        used_basis.append(copy_basis)
        simplex_table = result_move[2]

        print_simplex_table(simplex_table)

    if not is_end:
        print("Функция неограничена")
        return

    # проверяем кол-во отрицательых коэф в функции
    for i in range(0, len(simplex_table[-1]) - 1):
        if simplex_table[-1][i] < 0:
            print("Функция неограничена")
            return

    print_answer(basis, simplex_table, method)


def solve_artificial_basis_method(function, limits, method):
    if method == Method.MAXIMIZE:
        for i in range(0, len(function)):
            function[i] *= -1



    rank_matrix, pos_zero_row = get_rang_matrix(limits)
    print("Ранг матрицы", rank_matrix)
    print("Позиции нулевых ограничений", pos_zero_row)

    # меняем знак если отриц. своб. коэф
    simplex_table = []
    for i in range(0, len(limits)):
        if limits[i][-1] < 0:
            for j in range(0, len(limits[i])):
                limits[i][j] *= -1

        if i not in pos_zero_row:
            simplex_table.append(limits[i])

    simplex_table.append(function)

    print("Исходная задача")
    print_simplex_table(simplex_table)

    new_limits = []


    count_variables = len(function) + rank_matrix - 1
    basis = [i for i in range(len(function) - 1, count_variables)]

    for i in range(0, len(limits)):
        new_limit = [Fraction(0, 1) for i in range(count_variables + 1)]

        if i < len(basis):
            new_limit[basis[i]] = Fraction(1, 1)

        for j in range(len(limits[0]) - 1):
            new_limit[j] = limits[i][j]
        new_limit[-1] = limits[i][-1]

        if i not in pos_zero_row:
            new_limits.append(new_limit)

    # Пересчитываем значение функции
    new_function = [Fraction(0, 1) for _ in range(count_variables + 1)]

    for j in range(0, count_variables + 1):
        if j in basis:
            continue

        sum_in_column = Fraction(0, 1)
        for i in range(len(new_limits)):
            sum_in_column += new_limits[i][j]
        new_function[j] = sum_in_column * -1

    supporting_simplex_table = []
    for new_limit in new_limits:
        supporting_simplex_table.append(new_limit)
    supporting_simplex_table.append(new_function)

    # interactive_simplex_method(supporting_simplex_table)

    print("Вспомогательная задача")
    print_simplex_table(supporting_simplex_table)

    is_end = False

    used_basis = []
    for i in range(1, 20):
        print("Шаг симплекс метода", i)
        result_move = move_simplex_method(basis, supporting_simplex_table, used_basis)

        if result_move == []:
            print("Функция неограничена")
            return

        if result_move[0]:
            # метод закончке
            print("Базис подобран")
            print(*basis)
            is_end = True
            break


        basis = result_move[1]
        copy_basis = copy.deepcopy(basis)
        used_basis.append(copy_basis)
        supporting_simplex_table = result_move[2]

        print_simplex_table(supporting_simplex_table)

    if not is_end:
        print("Функция неограничена")
        return

    # проверяем есть ли искуственные переменные в базисе
    for i in range(0, len(basis)):
        if i >= len(basis):
            continue

        if basis[i] >= len(simplex_table[0]) - 1:
            print("В базисе остались искуственные переменные")

            is_ok_to_change_basis = False
            for j in range(0, len(simplex_table[0]) - 1):
                print("Новый шаг")
                print(basis)
                copy_table = copy.deepcopy(simplex_table)
                print_simplex_table(simplex_table)
                if j not in basis:
                    print(basis)
                    old_variable = basis[i]
                    basis[i] = j
                    copy_table = go_to_base(basis, copy_table)
                    if copy_table == []:
                        basis[i] = old_variable
                        continue
                    else:
                        real_basis = check_basis_after_change(copy_table, basis)
                        basis = real_basis
                        is_ok_to_change_basis = True
                        simplex_table = copy_table

            if not is_ok_to_change_basis:
                print("Функция неограничена")
                return



    # стандартный симплекс метод
    simplex_table = go_to_base(basis, simplex_table)
    real_basis = check_basis_after_change(simplex_table, basis)
    basis = real_basis



    if simplex_table == []:
        return

    solve_base_simplex_method(simplex_table, basis, method)
