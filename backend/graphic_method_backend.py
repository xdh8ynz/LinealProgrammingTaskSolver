import copy
from fractions import Fraction

from PySide6.QtCore import QObject, Signal
from backend.gauss_method import GaussMethod
from backend.simplex_method_backend import SimplexMethodSolver
from backend.supporting_functions import Helper
from method import Method


class GraphicMethodBackend(QObject):
    """
    Класс, содержащий функции для реализации графического метода
    """
    report_received = Signal(str)

    def __init__(self):
        super().__init__()

    @staticmethod
    def find_basis(table):
        """
        Реализует поиск базиса по матрице
        :param table: таблицы (двумерный массив)
        :return: базис переданной таблицы
        """
        basis = []
        for i in range(len(table[0]) - 1):
            for j in range(0, len(table)):
                if table[j][i] == 1:
                    cnt_zero = 0
                    for k in range(0, j):
                        if table[k][i] == 0:
                            cnt_zero += 1
                    for k in range(j + 1, len(table)):
                        if table[k][i] == 0:
                            cnt_zero += 1
                    if cnt_zero == len(table) - 1:
                        basis.append(i)
        return basis

    @staticmethod
    def change_function_to_basis(function, limits, basis):
        """
        Реализует перевод функции к переданному базису
        :param function: целевая функция
        :param limits: ограничения
        :param basis: базис
        :return: функцию в переданном базисе
        """
        for i in range(len(limits)):
            for j in range(len(limits[i])):
                if j not in basis:
                    if i >= len(basis):
                        continue
                    mn = function[basis[i]]
                    if j < len(limits[i]) - 1:
                        function[j] += limits[i][j] * mn * (-1)
                    else:
                        function[j] += limits[i][j] * mn

        result = []
        for i in range(len(limits[0])):
            if i not in basis:
                result.append(function[i])
        return result

    @staticmethod
    def change_limits_to_basis(limits, basis):
        """
        Реализует перевод ограничений к новому базису
        :param limits: ограничений
        :param basis: базис
        :return: ограничения в переданном базисе
        """
        new_limits = []
        for i in range(len(limits)):
            new_limit = []
            for j in range(len(limits[i])):
                if j not in basis:
                    if j <= len(limits[i]) - 1:
                        new_limit.append(limits[i][j] * -1)
            new_limits.append(new_limit)
        return new_limits

    @staticmethod
    def find_basis_to_new_system(limits, basis):
        """
        Реализует поиск нового базиса для исходной задачи
        :param limits: ограничения
        :param basis: базис
        :return: новый базис
        """
        new_basis = []
        for i in range(len(limits[0]) - 1):
            if i not in basis:
                new_basis.append(i)
        return new_basis

    @staticmethod
    def is_point_in_polygon(point, limits):
        """
        Реализует проверку, принадлежит ли точка области, образуемой множеством ограничений
        :param point: координаты точки
        :param limits: список ограничений
        :return: True, если точка принадлежит области, иначе False
        """
        point_is_peak = True
        for i in range(len(limits)):
            if (len(limits[0]) == 4) and (
                    limits[i][0] * point[0] + limits[i][1] * point[1] + limits[i][2] * point[2] < limits[i][3]):
                point_is_peak = False
                break
            if (len(limits[0]) == 3) and (limits[i][0] * point[0] + limits[i][1] * point[1] < limits[i][2]):
                point_is_peak = False
                break
            if (len(limits[0]) == 2) and (limits[i][0] * point[0] < limits[i][1]):
                point_is_peak = False
                break
        return point_is_peak

    @staticmethod
    def get_value_function_in_peak(function, peak):
        """
        Возвращает значение функции в вершине
        :param function: функция
        :param peak: вершина
        :return: значение функции в вершине
        """
        if len(function) == 4:
            return function[0]*peak[0] + function[1]*peak[1] + function[2]*peak[2] + function[3]
        if len(function) == 3:
            return function[0] * peak[0] + function[1] * peak[1] + function[2]
        return function[0] * peak[0] + function[1]

    @staticmethod
    def get_point_answer(peak, old_basis, new_basis, new_limits, count_var):
        """
        Возвращает точку, являющуюся ответом
        :param peak: вершина
        :param old_basis: старый базис
        :param new_basis: новый базис
        :param new_limits: новые ограничения
        :param count_var кол-во переменных
        :return: точку, являющуюся ответом (ту, в которой достигается минимум/максимум)
        """
        point = [Fraction(0, 1) for _ in range(count_var)]

        if not peak:
            return []

        for i in range(len(new_basis)):
            point[new_basis[i]] = peak[i]


        for i in range(len(old_basis)):
            if len(new_limits[0]) == 4:
                point[old_basis[i]] = new_limits[i][0] * peak[0] + new_limits[i][1] * peak[1] + new_limits[i][2] * peak[2] + new_limits[i][3] * -1
            elif len(new_limits[0]) == 3:
                point[old_basis[i]] = new_limits[i][0] * peak[0] + new_limits[i][1] * peak[1] + new_limits[i][2] * -1
            elif len(new_limits[0]) == 2:
                point[old_basis[i]] = new_limits[i][0] * peak[0] + new_limits[i][1] * -1

        return point

    @staticmethod
    def check_answer(point, old_limits):
        """
        Реализует проверку, подходит ли точка в старые ограничения
        :param point: точка
        :param old_limits: список ограничений
        :return: True, если принадлежит, False иначеее
        """
        for i in range(len(old_limits)):
            res = 0
            for j in range(len(point)):
                res += old_limits[i][j] * point[j]

            if res < old_limits[i][-1]:
                return False
        return True

    @staticmethod
    def check_function_is_limited(limits, function, method):
        """
        Проверяет, ограничена функция или нет
        :param limits: список ограничений
        :param function: целевая функция
        :param method: метод (минимизировать, максимизировать)
        :return: True, если ограничена, False иначе
        """
        simplex_method_solver = SimplexMethodSolver()

        result_artificial_basis_method = simplex_method_solver.solve_artificial_basis_method(copy.deepcopy(function),
                                                                                             copy.deepcopy(limits),
                                                                                             method, False)
        if not result_artificial_basis_method:
            return False

        return True

    def find_points_in_polygon(self, limits, peaks):
        """
        Возвращает список точек, принадлежащий многоугольнику, образованным ограничениями
        :param limits: список ограничений
        :param peaks: вершины
        :return: список точек
        """
        points = [peak for peak in peaks]
        for i in range(100):
            for j in range(100):
                if self.is_point_in_polygon([i, j], limits):
                    if [i, j] not in points:
                        points.append([i, j])
        return points

    def find_peaks_3d(self, limits, old_basis, new_basis, count_var):
        """
        Реализует поиск вершин для графического 3D метода
        :param limits: список ограничения
        :param old_basis: исходный базис
        :param new_basis: базис текущий
        :param count_var: количество переменных в исходной задаче
        :return: список вершин
        """
        peaks = []

        if len(limits[0]) != 4:
            return []

        limits.append([Fraction(1, 1), Fraction(0, 1), Fraction(0, 1), Fraction(0, 1)])
        limits.append([Fraction(0, 1), Fraction(1, 1), Fraction(0, 1), Fraction(0, 1)])
        limits.append([Fraction(0, 1), Fraction(0, 1), Fraction(1, 1), Fraction(0, 1)])

        for i in range(len(limits)):
            for j in range(len(limits)):
                if i == j:
                    continue
                for k in range(len(limits)):
                    if k == i or k == j:
                        continue

                    matrix = [copy.deepcopy(limits[i]), copy.deepcopy(limits[j]), copy.deepcopy(limits[k])]
                    GaussMethod.implement_straight_stoke(matrix)
                    GaussMethod.implement_reverse_stroke(matrix)
                    point_potential = [matrix[0][-1], matrix[1][-1], matrix[2][-1]]
                    print("ПОТЕНЦИАЛЬНАЯ ТОЧКА", point_potential)

                    if point_potential in peaks:
                        continue

                    point_ans = self.get_point_answer(copy.deepcopy(point_potential), old_basis, new_basis, copy.deepcopy(limits),
                                                      count_var)

                    print("ТОЧКА ОТВЕТ", point_ans)

                    if not isinstance(point_ans, list):
                        continue

                    is_positive_point = True
                    for coord in point_ans:
                        if coord < 0:
                            is_positive_point = False

                    if is_positive_point and self.is_point_in_polygon(point_potential, limits):
                        peaks.append(point_potential)

        return peaks

    def find_peaks_2d(self, limits, old_basis, new_basis, count_var):
        """
        Возвращает список вершин многоугольника для двумерного способа, заданного ограничениями
        :param limits: список ограничений
        :param old_basis: исходный базис
        :param new_basis: текущий базис
        :param count_var количество переменных в исходной задаче
        :return: список вершин
        """
        peaks = []

        print("СПИСОК в find_peaks")
        Helper.print_matrix(limits)

        if len(limits[0]) == 3:
            limits.append([Fraction(1, 1), Fraction(0, 1), Fraction(0, 1)])
            limits.append([Fraction(0, 1), Fraction(1, 1), Fraction(0, 1)])
        elif len(limits[0]) == 2:
            limits.append([Fraction(1, 1), Fraction(0, 1)])

        for i in range(len(limits)):
            for j in range(len(limits)):
                if j == i:
                    continue

                matrix = [copy.deepcopy(limits[i]), copy.deepcopy(limits[j])]
                GaussMethod.implement_straight_stoke(matrix)
                GaussMethod.implement_reverse_stroke(matrix)
                point_potential = [matrix[0][-1], matrix[1][-1]]

                print("ПОТЕНЦИАЛЬНАЯ ТОЧКА", point_potential)

                if point_potential in peaks:
                    continue

                point_ans = self.get_point_answer(copy.deepcopy(point_potential), old_basis, new_basis, limits, count_var)

                is_positive_point = True
                for coord in point_ans:
                    if coord < 0:
                        is_positive_point = False

                if is_positive_point and self.is_point_in_polygon(point_potential, limits):
                    peaks.append(point_potential)

        if len(limits[0]) == 2:
            for i in range(len(limits)):
                matrix = [copy.deepcopy(limits[i])]
                GaussMethod.implement_straight_stoke(matrix)
                GaussMethod.implement_reverse_stroke(matrix)
                point_potential = [matrix[0][-1], Fraction(0, 1)]

                if point_potential in peaks:
                    continue

                if self.is_point_in_polygon(point_potential, limits):
                    peaks.append(point_potential)

        return peaks

    def find_minimum(self, function, peaks):
        """
        Возвращает точку и значение минимума
        :param function: целевая функция
        :param peaks: вершина
        :return: точку и значение, в которой достигается минимум целевой функции
        """
        answer = []

        if len(peaks) == 0:
            self.report_received.emit("Не удалось свести задачу к двумерной") # TODO: переделать
            return [answer, []]

        min_value = self.get_value_function_in_peak(function, peaks[0])
        point = peaks[0]

        for i in range(1, len(peaks)):
            func = self.get_value_function_in_peak(function, peaks[i])
            if func < min_value:
                min_value = func
                point = peaks[i]

        return [point, min_value]

    def find_maximum(self, function, peaks):
        """
        Возвращает точку и значение максимума
        :param function: целевая функция
        :param peaks: вершина
        :return: точка, в которой достигается максимум
        """
        answer = []

        if len(peaks) == 0:
            return [[], answer]

        max_value = self.get_value_function_in_peak(function, peaks[0])
        point = peaks[0]

        for i in range(1, len(peaks)):
            func = self.get_value_function_in_peak(function, peaks[i])
            if func > max_value:
                max_value = func
                point = peaks[i]

        return [point, max_value]

    def find_answer_classic(self, old_basis, new_basis, new_limits, function, peaks, method, count_var):
        """
        Возвращает ответ на поставленную задачу (графический метод классический)
        :param old_basis: старый базис
        :param new_basis: новый базис
        :param new_limits: список ограничений
        :param function: целевая функция
        :param peaks: вершины
        :param method: метод (минимизировать, максимизировать)
        :param count_var кол-во переменных
        :return: точку и значение функции
        """

        print(method)

        if method == Method.MINIMIZE:
            value_peak, value_func = self.find_minimum(function, peaks)
        else:
            value_peak, value_func = self.find_maximum(function, peaks)

        point = self.get_point_answer(value_peak, old_basis, new_basis, new_limits, count_var)
        return [point, value_func]

    def find_answer_integer_3d(self, peaks, old_basis, new_basis, new_limits, function, method, count_var):
        """
        Реализует поиск решений для целочисленной задачи для трехмерного способа
        :param peaks: список вершнин
        :param old_basis: базис исходной задачи
        :param new_basis: новый базис
        :param new_limits: список ограничений
        :param function: целевая функция
        :param method: метод (минизировать, максимизировать)
        :param count_var: количество переменных в исходной задаче
        :return: точку и значение функции
        """
        points = []
        min_x = min([peak[0] for peak in peaks])
        max_x = max([(peak[0]) for peak in peaks])

        min_y = min([(peak[1]) for peak in peaks])
        max_y = max([(peak[1]) for peak in peaks])

        min_z = min([(peak[2]) for peak in peaks])
        max_z = max([(peak[2]) for peak in peaks])

        for x in range(int(min_x) - 1, int(max_x) + 1):
            for y in range(int(min_y) - 1, int(max_y) + 1):
                for z in range(int(min_z) - 1, int(max_z) + 1):
                    point = [Fraction(x, 1), Fraction(y, 1), Fraction(z, 1)]

                    point_ans = self.get_point_answer(point, old_basis, new_basis, new_limits, count_var)

                    is_int_point = True
                    for i in range(len(point_ans)):
                        if point_ans[i].denominator != 1 or point_ans[i] < 0:
                            is_int_point = False

                    if is_int_point and self.is_point_in_polygon(point, new_limits):
                        points.append(point)

        return self.find_answer_classic(old_basis, new_basis, new_limits, function, points, method, count_var)

    def find_answer_integer_2d(self, peaks, old_basis, new_basis, new_limits, function, method, count_var):
        """
        Реализует поиск ответа на целочисленную графическую задачу
        :param peaks: вершины в многоугольнике
        :param old_basis: старый базис
        :param new_basis: новый базис
        :param new_limits: новые ограничения
        :param function: функция
        :param method: метод
        :param count_var: кол-во переменных
        :return: ответ (точка, решения)
        """
        points = []

        Helper.print_matrix([function])
        Helper.print_matrix(new_limits)

        min_x = min([peak[0] for peak in peaks])
        max_x = max([(peak[0]) for peak in peaks])

        min_y = min([(peak[1]) for peak in peaks])
        max_y = max([(peak[1]) for peak in peaks])

        for x in range(int(min_x) - 1, int(max_x) + 1):
            for y in range(int(min_y) - 1, int(max_y) + 1):
                point = [Fraction(x, 1), Fraction(y, 1)]

                point_ans = self.get_point_answer(point, old_basis, new_basis, new_limits, count_var)

                is_int_point = True
                for i in range(len(point_ans)):
                    if point_ans[i].denominator != 1 or point_ans[i] < 0:
                        is_int_point = False

                if is_int_point and self.is_point_in_polygon(point, new_limits):
                    points.append(point)

        return self.find_answer_classic(old_basis, new_basis, new_limits, function, points, method, count_var)

    def solve_3d(self, function, limits, method, basis):
        """
        Реализует решение графической задачи для трехмерного метода
        :param function: целевая функция
        :param limits: список ограничений
        :param method: метод
        :param basis: базис
        :return: функцию, ограничения, новый базис, ответ на классическую задачу и на целочисленную
        """
        # Удаляем нулевые строки из матрицы, если такие есть
        limits = Helper.delete_zero_rows_from_matrix(limits)

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        print("метод", method)

        if not limits:
            report = "Невозможно свести задачу к трехмерной"
            self.report_received.emit(report)
            return []

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            report = "Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна"
            self.report_received.emit(report)
            return []

        if not self.check_function_is_limited(limits, function, method):
            report = "Функция неограничена"
            print(report)
            self.report_received.emit(report)
            return []

        count_var = len(limits[0]) - 1

        simplex_table = SimplexMethodSolver.create_simplex_table(copy.deepcopy(function), copy.deepcopy(limits),
                                                                 pos_zero_row)

        simplex_table = SimplexMethodSolver.go_to_base(copy.deepcopy(basis), copy.deepcopy(simplex_table))

        if not simplex_table:
            report = "Не получилось перейти к базису"
            print(report)
            self.report_received.emit(report)
            return []

        for i in range(len(simplex_table) - 1):
            if simplex_table[i][-1] < 0:
                report = "После перехода к базису оказался отрицательный свободный член. Не удалось перейти к переданному базису"
                print(report)
                self.report_received.emit(report)
                return []

        print("ТАБЛИЦА ПОСЛЕ ПЕРЕХОДА К НОВОМУ БАЗИСУ")
        Helper.print_matrix(simplex_table)

        basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(simplex_table, basis)

        new_function = self.change_function_to_basis(function, copy.deepcopy(simplex_table[0:-1]), basis)
        print("НОВАЯ ФУНКЦИЯ")
        Helper.print_matrix([new_function])

        new_limits = self.change_limits_to_basis(copy.deepcopy(simplex_table[0:-1]), basis)
        print("НОВЫЕ ОГРАНИЧЕНИЯ")
        Helper.print_matrix(new_limits)

        new_basis = self.find_basis_to_new_system(copy.deepcopy(simplex_table[0:-1]), basis)
        print("НОВЫЙ БАЗИС", new_basis)
        print("НОВЫЙ БАЗИС", new_basis)

        if len(new_basis) != 3:
            report = "Не удалось свести задачу к трехмерной. Не решить задачу графическим 3D методом"
            print(report)
            self.report_received.emit(report)
            return []

        peaks = self.find_peaks_3d(copy.deepcopy(new_limits), basis, new_basis, count_var)
        print("ПОЛУЧЕНЫ ВЕРШИНЫ", len(peaks))
        Helper.print_matrix(peaks)
        print("ВЫВОД ВЕРШИН ЗАКОНЧЕН")

        answer_classic = self.find_answer_classic(basis, new_basis, new_limits, new_function, peaks, method, count_var)
        print("ОТВЕТ", answer_classic)

        if not self.check_answer(answer_classic[0], limits):
            report = "Не удалось решить задачу с переданным базисом"
            print(report)
            self.report_received.emit(report)
            return []

        answer_integer = self.find_answer_integer_3d(peaks, basis, new_basis, new_limits, new_function, method, count_var)

        print("ОТВЕТ НА ЦЕЛОЧИСЛЕННУЮ ЗАДАЧУ", answer_integer)

        return [new_function, new_limits, new_basis, peaks, answer_classic, answer_integer]

    def solve_2d(self, function, limits, method, basis):
        """
        Решает исходную задачу графическим методом
        :param function: целевая функция
        :param limits: список ограничений
        :param method: метод (минизировать, максимизировать)
        :param basis: базиси
        :return: пустой список, если возникла ошибка, иначе
        список (функция, ограниченя, базис, вершины, точки, ответ (значеие - точка))
        """
        Helper.print_matrix(limits)

        # Удаляем нулевые строки из матрицы, если такие есть
        limits = Helper.delete_zero_rows_from_matrix(limits)

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        print("метод", method)

        if not limits:
            report = "Невозможно свести задачу к двумерной"
            self.report_received.emit(report)
            return []

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            report = "Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна"
            self.report_received.emit(report)
            return []

        if not self.check_function_is_limited(limits, function, method):
            report = "Функция неограничена"
            print(report)
            self.report_received.emit(report)
            return []

        count_var = len(limits[0]) - 1

        simplex_table = SimplexMethodSolver.create_simplex_table(copy.deepcopy(function), copy.deepcopy(limits),
                                                                 pos_zero_row)
        simplex_table = SimplexMethodSolver.go_to_base(copy.deepcopy(basis), copy.deepcopy(simplex_table))

        if not simplex_table:
            report = "Не получилось перейти к базису"
            print(report)
            self.report_received.emit(report)
            return []

        for i in range(len(simplex_table) - 1):
            if simplex_table[i][-1] < 0:
                report = "После перехода к базису оказался отрицательный свободный член. Не удалось перейти к переданному базису"
                print(report)
                self.report_received.emit(report)
                return []

        print("ТАБЛИЦА ПОСЛЕ ПЕРЕХОДА К НОВОМУ БАЗИСУ")
        Helper.print_matrix(simplex_table)

        basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(simplex_table, basis)


        new_function = self.change_function_to_basis(function, copy.deepcopy(simplex_table[0:-1]), basis)
        print("НОВАЯ ФУНКЦИЯ", new_function)

        new_limits = self.change_limits_to_basis(copy.deepcopy(simplex_table[0:-1]), basis)
        print("НОВЫЕ ОГРАНИЧЕНИЯ", new_limits)
        Helper.print_matrix(new_limits)

        new_basis = self.find_basis_to_new_system(copy.deepcopy(simplex_table[0:-1]), basis)
        print("НОВЫЙ БАЗИС", new_basis)

        if len(new_basis) > 2:
            report = "Не удалось свести задачу к двумерной или одномерной. Не решить задачу графическим 2D методом"
            print(report)
            self.report_received.emit(report)
            return []

        peaks = self.find_peaks_2d(copy.deepcopy(new_limits), basis, new_basis, count_var)
        print("ПОЛУЧЕНЫ ВЕРШИНЫ", len(peaks))
        Helper.print_matrix(peaks)
        print("ВЫВОД ВЕРШИН ЗАКОНЧЕН")

        points = self.find_points_in_polygon(new_limits, peaks)
        print("ПОЛУЧЕНЫ ТОЧКИ В ОБЛАСТИ")
        Helper.print_matrix(points)
        print("ВЫВОД ТОЧЕК В ОБЛАСТИ ЗАКОНЧЕН")

        answer_classic = self.find_answer_classic(basis, new_basis, new_limits, new_function, peaks, method, count_var)
        print("ОТВЕТ", answer_classic)

        if not self.check_answer(answer_classic[0], limits):
            report = "Не удалось решить задачу с переданным базисом"
            self.report_received.emit(report)
            return []

        answer_integer = self.find_answer_integer_2d(peaks, basis, new_basis, new_limits, new_function, method, count_var)

        return [new_function, new_limits, new_basis, peaks, points, answer_classic, answer_integer]
