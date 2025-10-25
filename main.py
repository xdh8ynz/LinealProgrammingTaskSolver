from simplex_method_backend import *
from simplex_method_backend import SimplexMethodSolver

if __name__ == "__main__":
    file_path = "tests/test_1.txt"

    file_data = []
    with open(file_path) as file:
        for line in file:
            file_data.append(line.split())

    # 1 строка - функция
    if len(file_data) < 1:
        print("Файл содержит некорректные данные: не удалось получить коэффициенты функции")
        exit(1)

    file_data = [x for x in file_data if x != []]

    # считываем размерость
    number_variables = int(file_data[0][0])
    number_limits = int(file_data[0][1])

    line_function = file_data[1]
    method = Method.MINIMIZE
    if line_function[-1] == "min":
        method = Method.MINIMIZE
    elif line_function[-1] == "max":
        method = Method.MAXIMIZE
    else:
        print(
            f"Файл содержит некорректные данные: {line_function[-1]}. "
            f"Функцию нужно либо минимизировать, либо максимизировать")

    function = Helper.parse_coefficients(number_variables, line_function[2:-2])

    limits = []
    for i in range(number_limits):
        limits.append(Helper.parse_coefficients(number_variables, file_data[2 + i]))

    reference_plan = []
    for i in range(number_variables):
        reference_plan.append(Fraction(int(file_data[-1][i]), 1))

    result_find_basis = SimplexMethodSolver.solve_artificial_basis_method(function, limits, method)

    if not result_find_basis:
        print("Не получилось подобрать опорный план для задачи")
    else:
        basis = result_find_basis[0]
        simplex_table = result_find_basis[1]
        SimplexMethodSolver.solve_base_simplex_method(simplex_table, basis, method)

