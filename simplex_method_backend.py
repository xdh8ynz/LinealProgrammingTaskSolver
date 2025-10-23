from enum import Enum
from fractions import Fraction

from supporting_functions import get_rang_matrix


class Method(Enum):
    MINIMIZE = 0,
    MAXIMIZE = 1


def print_simplex_table(table):
    print("===")
    print(table)
    for i in range(len(table)):
        if i >= len(table):
            continue
        for j in range(len(table[i])):
            print(table[i][j], sep="                 ", end="                 ")
        print()


def lead_to_a_new_basis(basis, simplex_table):
    # шаг 1. приводим к базису

    print("пытаемся привести к базису", basis)
    print_simplex_table(simplex_table)

    used_i = []
    for basis_j in basis:
        basis_i = -1

        for i in range(len(simplex_table) - 1):
            if simplex_table[i][basis_j] != 0 and i not in used_i:
                # нашли опорный элемент
                used_i.append(i)
                basis_i = i
                break

        if basis_i == -1:
            print("Не удалось привести к новому базису")
            return []

        # делим все элементы в строке на него
        pivot = simplex_table[basis_i][basis_j]

        for j in range(len(simplex_table[0])):
            simplex_table[basis_i][j] = simplex_table[basis_i][j] / pivot

        # вычитаем эту строку из всех строк
        for prev_row in range(0, basis_i):
            pivot = simplex_table[prev_row][basis_j] / simplex_table[basis_i][basis_j]
            for j in range(0, len(simplex_table[0])):
                simplex_table[prev_row][j] = simplex_table[prev_row][j] - pivot * simplex_table[basis_i][j]

        for next_row in range(basis_i + 1, len(simplex_table)):
            coef = simplex_table[next_row][basis_j] / simplex_table[basis_i][basis_j]
            for j in range(0, len(simplex_table[0])):
                simplex_table[next_row][j] = simplex_table[next_row][j] - coef * simplex_table[basis_i][j]

    print_simplex_table(simplex_table)

    return simplex_table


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


def get_index_of_negative_coefficients_of_function(simplex_table):
    for j in range(0, len(simplex_table[0]) - 1):
        # поверяем значение целевой функции

        if simplex_table[-1][j] < 0:

            # крайний случай: все значения в столлбце отрицательные, тогда функция неограничена
            is_only_negative_column = True
            for i in range(0, len(simplex_table) - 1):
                if simplex_table[i][j] > 0:
                    is_only_negative_column = False
                    break

            if is_only_negative_column:
                print("Функция неограничена")
                return -2

            # иначе, нашли переменную, которая войдет в базис
            return j

    return -1


def get_row_negative_free_coefficient(simplex_table):
    for i in range(0, len(simplex_table) - 1):
        if simplex_table[i][-1] < 0:
            return i
    return -1


def remove_negative_free_coefficients(basis, simplex_table):
    while True:
        pos_negative_free_coefficient = get_row_negative_free_coefficient(simplex_table)
        in_basis = -1
        if pos_negative_free_coefficient != -1:
            for i in range(0, len(simplex_table[0]) - 1):
                if i not in basis:
                    in_basis = i
                    break

            if in_basis == -1:
                print("Функция неограничена снизу")
                return []

            basis[pos_negative_free_coefficient] = in_basis
            lead_to_a_new_basis(basis, simplex_table)

        else:

            return [basis, simplex_table]


def apply_idle_speed(basis, simplex_table):

    #TODO: реализовать цикл, который будет проверять наличие отрицательных переменных в свободных
    # коэффициентах. Если они есть, то задача неразрешима

    #TODO: добавить адекватные границы
    for i in range(0, 100):
        # print("все еще этот цикл", i)
        pos_negative_free_coefficient = get_row_negative_free_coefficient(simplex_table)
        print("Позиция отрицательного свободого коэф", pos_negative_free_coefficient)
        print("Текущий базис", *basis)
        in_basis = -1
        if pos_negative_free_coefficient != -1:
            for k in range(0, len(simplex_table[0]) - 1):
                print("кандидат в базис из-за свободных", k)
                if k not in basis:
                    in_basis = k

                    if pos_negative_free_coefficient < len(basis):
                        out_basis = basis[pos_negative_free_coefficient]
                        basis[pos_negative_free_coefficient] = in_basis
                        print("Новый базис", *basis)
                        if lead_to_a_new_basis(basis, simplex_table) == []:
                            basis[pos_negative_free_coefficient] = out_basis
                            continue
                        else:
                            break

            if in_basis == -1:
                print("Функция неограничена снизу")
                return []
        else:
            break


    in_basis = get_index_of_negative_coefficients_of_function(simplex_table)

    if in_basis == -2:
        return []

    if in_basis == -1:
        return [True, basis, simplex_table]

    out_basis = -1  # индекс переменной которая выйдет из базиса
    ratio = 0

    # ищем первое значение (кандидат)
    for i in range(0, len(simplex_table) - 1):
        if simplex_table[i][in_basis] > 0 and simplex_table[i][-1] >= 0:
            ratio = simplex_table[i][-1] / simplex_table[i][in_basis]
            out_basis = i
            break

    if out_basis == -1:
        print("Целевая функция неограничена снизу")
        return []

    # подбираем минимум из отношений
    for i in range(out_basis + 1, len(simplex_table) - 1):
        if simplex_table[i][in_basis] > 0 and simplex_table[i][-1] >= 0:
            if simplex_table[i][-1] == 0:
                continue
            current_ratio = simplex_table[i][in_basis] / simplex_table[i][-1]
            if current_ratio < ratio:
                ratio = current_ratio
                out_basis = i

    # меняем переменную в базис:

    basis[out_basis] = in_basis

    print(basis)

    # приводим таблицу к новому базису
    lead_to_a_new_basis(basis, simplex_table)

    # проверяем что не появилось отрицательных коэффициентов
    pos_negative_free_coefficient = get_row_negative_free_coefficient(simplex_table)
    in_basis = -1
    if pos_negative_free_coefficient != -1:
        for i in range(0, len(simplex_table[0]) - 1):
            if i not in basis:
                in_basis = i
                break

        if in_basis == -1:
            print("Функция неограничена снизу")
            return []

        if pos_negative_free_coefficient < len(basis):
            basis[pos_negative_free_coefficient] = in_basis
            lead_to_a_new_basis(basis, simplex_table)

    return [basis, simplex_table]


"""
симплекс метод (без искуственного базиса)
"""


def solve_simplex_method_with_reference_plan(function, limits, reference_plan, method):
    # TODO: добавить расчет ранга матрицы. И кол-во базисных переменных чтобы было равно количеству этого ранга

    # TODO: добавить перевод (если в свободном отрицательное число (бета)) - то домножаем на -1

    if method == Method.MAXIMIZE:
        function = [x * -1 for x in function]

    basis = []  # индексы базисных переменных

    for i in range(len(reference_plan)):
        if reference_plan[i] != 0:
            basis.append(i)

    rank_limits = get_rang_matrix(limits)

    if len(basis) != rank_limits:
        print("Предложенный опорный план некорректен. Не соответствует рангу матрицы ограничений")

        print("Попробуем подобрать базис автоматически")
        trying_solve_with_random_basis(basis, function, limits, method)

    else:
        apply_simplex_method(basis, function, limits, method)


def trying_solve_with_random_basis(function, limits, method, rank):
    # TODO: реализовать перебор всех базисов до 16
    if rank == 1:
        for i_1 in range(0, len(function)):
            new_basis = [i_1]
            result_apply = apply_simplex_method(new_basis, function, limits, method)
            if result_apply:
                return [new_basis]
    elif rank == 2:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                new_basis = [i_1, i_2]
                result_apply = apply_simplex_method(new_basis, function, limits, method)
                if result_apply:
                    print("Успешно подобран", result_apply)
                    return [new_basis]
    elif rank == 3:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_1 == i_2:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 == i_1 or i_3 == i_2:
                        continue
                    new_basis = [i_1, i_2, i_3]
                    result_apply = apply_simplex_method(sorted(new_basis), function, limits, method)
                    if result_apply:
                        return [new_basis]
    elif rank == 4:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_1 == i_2:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 == i_2 or i_3 == i_1:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        new_basis = [i_1, i_2, i_3, i_4]
                        result_apply = apply_simplex_method(sorted(new_basis), function, limits, method)
                        if result_apply:
                            return [new_basis]
    elif rank == 5:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 == i_1 or i_3 == i_2:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            new_basis = [i_1, i_2, i_3, i_4, i_5]
                            result_apply = apply_simplex_method(sorted(new_basis), function, limits, method)
                            if result_apply:
                                return [new_basis]
    elif rank == 6:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                new_basis = [i_1, i_2, i_3, i_4, i_5, i_6]
                                result_apply = apply_simplex_method(sorted(new_basis), function, limits, method)
                                if result_apply:
                                    return [new_basis]
    elif rank == 7:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                for i_7 in range(0, len(function)):
                                    if i_7 in [i_1, i_2, i_3, i_4, i_5, i_6]:
                                        continue
                                    new_basis = [i_1, i_2, i_3, i_4, i_5, i_6, i_7]
                                    result_apply = apply_simplex_method(sorted(new_basis), function, limits, method)
                                    if result_apply:
                                        return [new_basis]
    elif rank == 8:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                for i_7 in range(0, len(function)):
                                    if i_7 in [i_1, i_2, i_3, i_4, i_5, i_6]:
                                        continue
                                    for i_8 in range(0, len(function)):
                                        if i_8 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7]:
                                            continue
                                        new_basis = [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8]
                                        result_apply = apply_simplex_method(sorted(new_basis), function, limits, method)
                                        if result_apply:
                                            return [new_basis]
    elif rank == 9:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                for i_7 in range(0, len(function)):
                                    if i_7 in [i_1, i_2, i_3, i_4, i_5, i_6]:
                                        continue
                                    for i_8 in range(0, len(function)):
                                        if i_8 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7]:
                                            continue
                                        for i_9 in range(0, len(function)):
                                            if i_9 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8]:
                                                continue
                                            new_basis = [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9]
                                            result_apply = apply_simplex_method(sorted(new_basis), function, limits,
                                                                                method)
                                            if result_apply:
                                                return [new_basis]
    elif rank == 10:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                for i_7 in range(0, len(function)):
                                    if i_7 in [i_1, i_2, i_3, i_4, i_5, i_6]:
                                        continue
                                    for i_8 in range(0, len(function)):
                                        if i_8 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7]:
                                            continue
                                        for i_9 in range(0, len(function)):
                                            if i_9 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8]:
                                                continue
                                            for i_10 in range(0, len(function)):
                                                if i_10 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9]:
                                                    continue
                                                new_basis = [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10]
                                                result_apply = apply_simplex_method(sorted(new_basis), function, limits,
                                                                                    method)
                                                if result_apply:
                                                    return [new_basis]
    elif rank == 11:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                for i_7 in range(0, len(function)):
                                    if i_7 in [i_1, i_2, i_3, i_4, i_5, i_6]:
                                        continue
                                    for i_8 in range(0, len(function)):
                                        if i_8 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7]:
                                            continue
                                        for i_9 in range(0, len(function)):
                                            if i_9 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8]:
                                                continue
                                            for i_10 in range(0, len(function)):
                                                if i_10 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9]:
                                                    continue
                                                for i_11 in range(0, len(function)):
                                                    if i_11 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10]:
                                                        continue

                                                    new_basis = [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10,
                                                                 i_11]
                                                    result_apply = apply_simplex_method(sorted(new_basis), function,
                                                                                        limits,
                                                                                        method)
                                                    if result_apply:
                                                        return [new_basis]
    elif rank == 12:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                for i_7 in range(0, len(function)):
                                    if i_7 in [i_1, i_2, i_3, i_4, i_5, i_6]:
                                        continue
                                    for i_8 in range(0, len(function)):
                                        if i_8 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7]:
                                            continue
                                        for i_9 in range(0, len(function)):
                                            if i_9 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8]:
                                                continue
                                            for i_10 in range(0, len(function)):
                                                if i_10 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9]:
                                                    continue
                                                for i_11 in range(0, len(function)):
                                                    if i_11 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10]:
                                                        continue
                                                    for i_12 in range(0, len(function)):
                                                        if i_12 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10,
                                                                    i_11]:
                                                            continue
                                                        new_basis = [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10,
                                                                     i_11, i_12]
                                                        result_apply = apply_simplex_method(sorted(new_basis), function,
                                                                                            limits,
                                                                                            method)
                                                        if result_apply:
                                                            return [new_basis]
    elif rank == 13:
        for i_1 in range(0, len(function)):
            for i_2 in range(0, len(function)):
                if i_2 == i_1:
                    continue
                for i_3 in range(0, len(function)):
                    if i_3 in [i_1, i_2]:
                        continue
                    for i_4 in range(0, len(function)):
                        if i_4 in [i_1, i_2, i_3]:
                            continue
                        for i_5 in range(0, len(function)):
                            if i_5 in [i_1, i_2, i_3, i_4]:
                                continue
                            for i_6 in range(0, len(function)):
                                if i_6 in [i_1, i_2, i_3, i_4, i_5]:
                                    continue
                                for i_7 in range(0, len(function)):
                                    if i_7 in [i_1, i_2, i_3, i_4, i_5, i_6]:
                                        continue
                                    for i_8 in range(0, len(function)):
                                        if i_8 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7]:
                                            continue
                                        for i_9 in range(0, len(function)):
                                            if i_9 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8]:
                                                continue
                                            for i_10 in range(0, len(function)):
                                                if i_10 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9]:
                                                    continue
                                                for i_11 in range(0, len(function)):
                                                    if i_11 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10]:
                                                        continue
                                                    for i_12 in range(0, len(function)):
                                                        if i_12 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9, i_10,
                                                                    i_11]:
                                                            continue
                                                        for i_13 in range(0, len(function)):
                                                            if i_13 in [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9,
                                                                        i_10, i_11, i_12]:
                                                                continue
                                                            new_basis = [i_1, i_2, i_3, i_4, i_5, i_6, i_7, i_8, i_9,
                                                                         i_10,
                                                                         i_11, i_12, i_13]
                                                            result_apply = apply_simplex_method(sorted(new_basis),
                                                                                                function,
                                                                                                limits,
                                                                                                method)
                                                            if result_apply:
                                                                return [new_basis]
    # TODO: ДОБАВИТЬ В ЧУДОВИЩЕ ЦИКЛОВ
    return []


def apply_simplex_method(basis, function, limits, method):
    simplex_table = []
    for i in range(len(limits)):
        simplex_table.append(limits[i])
    simplex_table.append(function)

    print_simplex_table(simplex_table)

    simplex_table = lead_to_a_new_basis(basis, simplex_table)
    if simplex_table == []:
        print("vihod")
        return False

    print_simplex_table(simplex_table)

    # сам симлпекс метод

    # TODO: убрать бесконечный цикл
    for i in range(10):
        result_iteration = apply_idle_speed(basis, simplex_table)
        if result_iteration == []:
            # попробуем перебрать все возможные варианты
            return False

        if len(result_iteration) > 2:
            print_simplex_table(simplex_table)
            basis = result_iteration[1]
            simplex_table = result_iteration[2]
            print_answer(basis, simplex_table, method)
            return True

        basis = result_iteration[0]
        simplex_table = result_iteration[1]
        print_simplex_table(simplex_table)

    return False


def is_basis_has_artificial_variables(basis, count_variables):
    for pos_base_variable in basis:
        if pos_base_variable >= count_variables:
            return True
    return False


def replace_artificial_variables_in_basis(basis, simplex_table):
    # проверяем есть ли искуственные переменные в базисе
    count_variables_in_original_task = len(simplex_table[0]) - len(simplex_table)
    print(count_variables_in_original_task)

    print("исходный базис", basis, count_variables_in_original_task)
    for i in range(len(basis)):
        position_base_variable = basis[i]
        if position_base_variable >= count_variables_in_original_task:
            print("Нужно поменять", position_base_variable)
            # данная переменная является искуственной
            for j in range(count_variables_in_original_task):
                if j not in basis:
                    basis[i] = j
                    print("новый базис", basis)
                    simplex_table = lead_to_a_new_basis(basis, simplex_table)
                    break

    return [is_basis_has_artificial_variables(basis, count_variables_in_original_task), basis]


def solve_artificial_basis_method(function, limits, method):
    if method == Method.MAXIMIZE:
        function = [x * -1 for x in function]

    rang_limits = get_rang_matrix(limits)

    # Формируем вспомогательную задачу
    count_variables = len(function) + rang_limits - 1

    basis = [i for i in range(len(function) - 1, count_variables)]

    print("BASIS EXAMPLE", basis)

    new_limits = []

    for i in range(0, len(limits)):
        new_limit = [Fraction(0, 1) for i in range(count_variables + 1)]

        if i < len(basis):
            new_limit[basis[i]] = Fraction(1, 1)

        for j in range(len(limits[0]) - 1):
            new_limit[j] = limits[i][j]
        new_limit[-1] = limits[i][-1]

        new_limits.append(new_limit)

    # Пересчитываем значение функции
    new_function = [Fraction(0, 1) for _ in range(count_variables + 1)]

    for j in range(0, count_variables + 1):
        if j in basis:
            continue

        sum_in_column = Fraction(0, 1)
        for i in range(len(limits)):
            sum_in_column += new_limits[i][j]
        new_function[j] = sum_in_column * -1

    supporting_simplex_table = []
    for new_limit in new_limits:
        supporting_simplex_table.append(new_limit)
    supporting_simplex_table.append(new_function)

    print_simplex_table(supporting_simplex_table)

    while True:
        result_iteration = apply_idle_speed(basis, supporting_simplex_table)
        if result_iteration == []:
            print("Не получилось подобрать базис методом искусственного базиса. Попробуем подобрать его вручую")
            basis = [i for i in range(len(limits))]
            apply_simplex_method(basis, function, limits, method)
            return

        if len(result_iteration) > 2:
            basis = result_iteration[1]
            supporting_simplex_table = result_iteration[2]
            break

        basis, supporting_simplex_table = result_iteration[0], result_iteration[1]
        print_simplex_table(supporting_simplex_table)

    print_simplex_table(supporting_simplex_table)

    print("Подобран базис", basis)

    # Вспомогательная задача завершена

    # проверяем есть ли искуственные в базисе

    result_replace = replace_artificial_variables_in_basis(basis, supporting_simplex_table)

    print(result_replace)

    if result_replace[0]:
        print("Не удалось избавиться от искуственнных переменных")
        return

    basis = result_replace[1]
    print("Наилучший базис", basis)

    # Решаем исходнцую
    if not apply_simplex_method(basis, function, limits, method):
        print("Функция неограничена")


    """if not apply_simplex_method(basis, function, limits, method):
        print("ФУНКЦИЯ ЧУДОВИЩЕ")
        basis = trying_solve_with_random_basis(function, limits, method, rang_limits)

        if basis == []:
            print("НЕ ПОДОБРАН БАЗИС В ЧУДОВИЩЕ")
        else:

            print("ПОДОБРАН БАЗИС В ЧУДОВИЩЕ", *basis)
"""