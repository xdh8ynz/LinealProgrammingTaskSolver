import copy
from fractions import Fraction

from gauss_method import GaussMethod
from method import Method

class Helper:
    """
    Класс, содержащий вспомогательные функции
    """

    @staticmethod
    def print_matrix(matrix):
        """
        Реализует вывод матрицы в консоль
        :param matrix: матрица
        """
        for i in range(len(matrix)):
            for j in range(len(matrix[i])):
                print(matrix[i][j], sep=" ", end=" ")
            print()

    @staticmethod
    def delete_zero_rows_from_matrix(matrix):
        pos_zero_rows = []
        for i in range(len(matrix)):
            is_only_zero_row = True
            for j in range(len(matrix[i])):
                if matrix[i][j] != 0:
                    is_only_zero_row = False
                    break

            if is_only_zero_row:
                pos_zero_rows.append(i)

        new_matrix = []
        for i in range(len(matrix)):
            if i not in pos_zero_rows:
                new_matrix.append(matrix[i])

        return new_matrix

    @staticmethod
    def get_rang_matrix(matrix):
        """
        Возвращает ранг матрицы и позицию нулевых строк, образовавшихся
        в результате прямого метода Гаусса
        :param matrix: матрица
        """
        # Считаем ранг матрицы методом Гаусса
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


        return [rang, pos_zero_row]

    @staticmethod
    def parse_coefficients(count_variable, line_coefficients):
        """
        Реализует парсинг строки, содержащей коэффициенты
        :param count_variable: количество переменных
        :param line_coefficients: строка, содержащая коэффициенты
        :return: массив, содержащий коэффициенты переданной строки
        """
        is_next_coefficient_negative = False
        is_next_coefficient_free = False
        coefficients = [Fraction(0, 1) for _ in range(count_variable + 1)]

        for coefficient in line_coefficients:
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
                            print(fraction[0])
                            number = Fraction(fraction[0])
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
                            number = Fraction(fraction[0])
                        else:
                            number = Fraction(int(fraction[0]), int(fraction[1]))

                if is_next_coefficient_negative:
                    number *= -1

                index_coefficient = int(coefficient[-1])
                if index_coefficient > count_variable:
                    print(f"Передано слагаемое, не соответсвующий размерности задачи: {index_coefficient}")
                    exit(1)

                coefficients[index_coefficient - 1] = number
                is_next_coefficient_free = False
                is_next_coefficient_negative = False

        return coefficients

    @staticmethod
    def read_task_from_file(file_path):
        """
        Реализует чтение задачи из файла
        :param file_path: путь к файлу
        :return: массив коэффициентов функции, ограничений и метод (максимизировать, минимизировать)
        """
        file_data = []
        with open(file_path) as file:
            for line in file:
                file_data.append(line.split())

        if len(file_data) < 1:
            print("Файл содержит некорректные данные: не удалось получить коэффициенты функции")
            exit(1)

        file_data = [x for x in file_data if x != []]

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

        return [function, limits, method]

