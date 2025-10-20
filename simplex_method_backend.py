from enum import Enum
from fractions import Fraction
from itertools import count


class Method(Enum):
    MINIMIZE = 0,
    MAXIMIZE = 1


def print_simplex_table(table):
    print("===")
    for i in range(len(table)):
        for j in range(len(table[0])):
            print(table[i][j], sep=" ", end=" ")
        print()


def lead_to_a_new_basis(basis, simplex_table):
    # шаг 1. приводим к базису
    used_i = []
    for basis_j in basis:
        basis_i = -1

        for i in range(len(simplex_table) - 1):
            print(basis_j)
            if simplex_table[i][basis_j] != 0 and i not in used_i:
                # нашли опорный элемент
                used_i.append(i)
                basis_i = i
                break

        if basis_i == -1:
            print("Не удалось привести матрицу к базису")
            exit(1)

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

    return simplex_table


def print_answer(basis, simplex_table, method):
    point = [0 for _ in range(len(simplex_table[0]) - 1)]
    for i in range(len(simplex_table) - 1):
        point[basis[i]] = simplex_table[i][-1]

    for i in range(len(point)):
        print(f"x{i+1} = {point[i]}")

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

    print("после изменения базиса из-за свободных")
    print(basis)

    in_basis = get_index_of_negative_coefficients_of_function(simplex_table)

    if in_basis == -2:
        return []

    if in_basis == -1:
        return [True, basis, simplex_table]

    out_basis = -1  # индекс переменной которая выйдет из базиса
    ratio = 0

    # ищем первое значение (кандидат)
    for i in range(0, len(simplex_table) - 1):
        if simplex_table[i][in_basis] > 0 and simplex_table[i][-1] > 0:
            ratio = simplex_table[i][-1] / simplex_table[i][in_basis]
            out_basis = i
            break

    if out_basis == -1:
        print("Целевая функция неограничена снизу")
        return []

    # подбираем минимум из отношений
    for i in range(out_basis + 1, len(simplex_table) - 1):
        if simplex_table[i][in_basis] > 0 and simplex_table[i][-1] > 0:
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

        basis[pos_negative_free_coefficient] = in_basis
        lead_to_a_new_basis(basis, simplex_table)

    print("после изменения базиса из-за свободных")
    print(basis)


    return [basis, simplex_table]

"""
симплекс метод (без искуственного базиса)
"""
def solve_simplex_method_with_reference_plan(function, limits, reference_plan, method):

    # TODO: добавить расчет ранга матрицы. И кол-во базисных переменных чтобы было равно количеству этого ранга

    # TODO: добавить перевод (если в свободном отрицательное число (бета)) - то домножаем на -1

    if method == Method.MAXIMIZE:
        function = [x*-1 for x in function]

    basis = []  # индексы базисных переменных

    for i in range(len(reference_plan)):
        if reference_plan[i] != 0:
            basis.append(i)

    if len(basis) != len(limits):
        print("Предложенный опорный план некорректен")
        exit(1)

    apply_simplex_method(basis, function, limits, method)


def apply_simplex_method(basis, function, limits, method):
    simplex_table = []
    for i in range(len(limits)):
        simplex_table.append(limits[i])
    simplex_table.append(function)

    lead_to_a_new_basis(basis, simplex_table)

    # сам симлпекс метод

    # TODO: убрать бесконечный цикл
    while True:
        result_iteration = apply_idle_speed(basis, simplex_table)
        if result_iteration == []:
            print_simplex_table(simplex_table)
            break

        if len(result_iteration) > 2:
            print_simplex_table(simplex_table)
            basis = result_iteration[1]
            simplex_table = result_iteration[2]
            print_answer(basis, simplex_table, method)
            break

        basis = result_iteration[0]
        simplex_table = result_iteration[1]
        print_simplex_table(simplex_table)


def solve_artificial_basis_method(function, limits, method):
    if method == Method.MAXIMIZE:
        function = [x * -1 for x in function]

    # Формируем вспомогательную задачу
    count_variables = len(function) + len(limits) - 1

    basis = [i for i in range(len(function)-1, count_variables)]

    new_limits = []

    for i in range(0, len(limits)):
        new_limit = [Fraction(0,1) for i in range(count_variables + 1)]
        new_limit[basis[i]] = Fraction(1, 1)

        for j in range(len(limits[0]) - 1):
            new_limit[j] = limits[i][j]
        new_limit[-1] = limits[i][-1]

        new_limits.append(new_limit)

    # Пересчитываем значение функции
    new_function = [Fraction(0, 1) for i in range(count_variables + 1)]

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

    # Решаем исходнцую
    apply_simplex_method(basis, function, limits, method)

