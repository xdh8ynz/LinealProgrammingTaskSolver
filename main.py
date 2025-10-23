from fractions import Fraction
from simplex_method_backend import *
from supporting_functions import *


def parse_coefficients(count_variable, line_function_coefficients):
    is_next_coefficient_negative = False
    is_next_coefficient_free = False
    coefficients = [Fraction(0, 1) for _ in range(count_variable + 1)]

    for coefficient in line_function_coefficients:
        if len(coefficient) == 1 and not str(coefficient).isdigit():
            # знак (+ или -)

            if is_next_coefficient_negative:
                print(f"Файл содержит некорректные данные. Ожидался коэффициент при x")
                exit(1)

            if coefficient not in ["-", "+", "="]:
                print(f"Файл содержит некорректные данные {coefficient}")
                exit(1)

            if coefficient == "-":
                is_next_coefficient_negative = True
            elif coefficient == "=":
                is_next_coefficient_free = True
                is_next_coefficient_negative = False
            else:
                is_next_coefficient_negative = False
        else:
            if "x" not in coefficient and is_next_coefficient_free:
                if "/" in coefficient:
                    fraction = coefficient.split("/")
                    numerator = int(fraction[0])
                    denominator = int(fraction[1])
                    coefficients[-1] = Fraction(numerator, denominator)
                else:
                    coefficients[-1] = Fraction(int(coefficient), 1)
                    is_next_coefficient_free = False
                    is_next_coefficient_negative = False
                continue

            if coefficient[0] == "-":
                if len(coefficient[1:-2]) == 0:
                    number = Fraction(1, 1)
                else:
                    fraction = coefficient[1:-2].split("/")
                    if len(fraction) == 0:
                        print(f"Некорректное содержимое в файле: {fraction}")
                        exit(1)
                    elif len(fraction) == 1:
                        number = Fraction(int(fraction[0]), 1)
                    else:
                        number = Fraction(int(fraction[0]), int(fraction[1]))

                number *= -1
            else:
                if len(coefficient[0:-2]) == 0:
                    number = Fraction(1, 1)
                else:
                    fraction = coefficient[0:-2].split("/")
                    if len(fraction) == 0:
                        print(f"Некорректное содержимое в файле: {fraction}")
                        exit(1)
                    elif len(fraction) == 1:
                        number = Fraction(int(fraction[0]), 1)
                    else:
                        number = Fraction(int(fraction[0]), int(fraction[1]))

            if is_next_coefficient_negative:
                number *= -1

            index_coefficient = int(coefficient[-1])
            if index_coefficient > number_variables:
                print(f"Передано слагаемое, не соответсвующий размерности задачи: {index_coefficient}")
                exit(1)

            coefficients[index_coefficient - 1] = number
            is_next_coefficient_free = False
            is_next_coefficient_negative = False

    return coefficients


# TODO: РЕАЛИЗОВАТЬ ПОИСК РАНГА МАТРИЦЫ И ПЕРЕШЕШАТЬ 3 ПОСЛЕДНИЕ (ОНИ НЕВЕРНЫ)

if __name__ == "__main__":
    file_path = "tests/test_33.txt"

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

    function = parse_coefficients(number_variables, line_function[2:-2])

    limits = []
    for i in range(number_limits):
        limits.append(parse_coefficients(number_variables, file_data[2 + i]))

    reference_plan = []
    for i in range(number_variables):
        reference_plan.append(Fraction(int(file_data[-1][i]), 1))

    print("Функция:", *function)
    print_matrix(limits)
    print("Опорный план:", *reference_plan)

    # solve_simplex_method_with_reference_plan(function, limits, reference_plan, method)
    solve_artificial_basis_method(function, limits, method)
