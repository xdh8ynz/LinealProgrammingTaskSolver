import copy
from fractions import Fraction

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QLabel

from gauss_method import GaussMethod
from method import Method
from simplex_method_backend import SimplexMethodSolver
from supporting_functions import Helper


class GraphicMethodBackend(QObject):
    def __init__(self):
        super().__init__()

    def find_basis(self, table):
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

    def change_function_to_basis(self, function, limits, basis):
        for i in range(len(limits)):
            for j in range(len(limits[i])):
                if j not in basis:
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

    def change_limits_to_basis(self, limits, basis):
        new_limits = []
        for i in range(len(limits)):
            new_limit = []
            for j in range(len(limits[i])):
                if j not in basis:
                    if j <= len(limits[i]) - 1:
                        new_limit.append(limits[i][j] * -1)
            new_limits.append(new_limit)
        return new_limits

    def find_basis_to_new_system(self, limits, basis):
        new_basis = []
        for i in range(len(limits[0]) - 1):
            if i not in basis:
                new_basis.append(i)
        return new_basis

    def is_point_in_polygon(self, point, limits):
        point_is_peak = True
        for i in range(len(limits)):
            if (len(limits[0]) == 3) and (limits[i][0] * point[0] + limits[i][1] * point[1] < limits[i][2]):
                point_is_peak = False
                break
            if (len(limits[0]) == 2) and (limits[i][0] * point[0] < limits[i][1]):
                point_is_peak = False
                break
        return point_is_peak

    def find_points_in_polygon(self, limits, peaks):
        points = [peak for peak in peaks]
        for i in range(100):
            for j in range(100):
                if self.is_point_in_polygon([i, j], limits):
                    if [i, j] not in points:
                        points.append([i, j])
        return points

    def find_peaks(self, limits):
        peaks = []

        if len(limits[0]) == 3:
            limits.append([Fraction(1, 1), Fraction(0, 1), Fraction(0, 1)])
            limits.append([Fraction(0, 1), Fraction(1, 1), Fraction(0, 1)])
        elif len(limits[0]) == 2:
            limits.append([Fraction(1, 1), Fraction(0, 1)])

        print(
            """
            Список тестовых ограничений
            """
        )

        Helper.print_matrix(limits)

        for i in range(len(limits)):
            for j in range(len(limits)):
                if j == i:
                    continue

                matrix = [copy.deepcopy(limits[i]), copy.deepcopy(limits[j])]

                print("до")
                Helper.print_matrix(matrix)

                GaussMethod.implement_straight_stoke(matrix)

                print("после прямого")
                Helper.print_matrix(matrix)

                GaussMethod.implement_reverse_stroke(matrix)
                print("после обратного")
                Helper.print_matrix(matrix)

                point_potential = [matrix[0][-1], matrix[1][-1]]

                print(point_potential)

                if point_potential in peaks:
                    continue

                if self.is_point_in_polygon(point_potential, limits):
                    peaks.append(point_potential)

        return peaks

    def get_value_function_in_peak(self, function, peak):
        if len(function) == 3:
            return function[0] * peak[0] + function[1] * peak[1] + function[2]
        return function[0] * peak[0] + function[1]

    def find_minimum(self, function, peaks):
        answer = []

        if len(peaks) == 0:
            return answer

        min = self.get_value_function_in_peak(function, peaks[0])
        point = peaks[0]

        for i in range(1, len(peaks)):
            func = self.get_value_function_in_peak(function, peaks[i])
            if func < min:
                min = func
                point = peaks[i]

        return [point, min]

    def find_maximum(self, function, peaks):
        answer = []

        if len(peaks) == 0:
            return answer

        max = self.get_value_function_in_peak(function, peaks[0])
        point = peaks[0]

        for i in range(1, len(peaks)):
            func = self.get_value_function_in_peak(function, peaks[i])
            if func > max:
                max = func
                point = peaks[i]

        return [point, max]

    def get_point_answer(self, peak, old_basis, new_basis, new_limits):
        count_var = len(new_basis) + len(new_limits)
        point = [Fraction(0, 1) for _ in range(count_var)]

        for i in range(len(new_basis)):
            point[new_basis[i]] = peak[i]

        for i in range(len(old_basis)):
            if len(new_limits[0]) == 3:
                point[old_basis[i]] = new_limits[i][0] * peak[0] + new_limits[i][1] * peak[1] + new_limits[i][2] * -1
            elif len(new_limits[0]) == 2:
                point[old_basis[i]] = new_limits[i][0] * peak[0] + new_limits[i][1] * -1

        return point

    def check_answer(self, point, old_limits):
        for i in range(len(old_limits)):
            res = 0
            for j in range(len(point)):
                res += old_limits[i][j] * point[j]

            if res < old_limits[i][-1]:
                return False
        return True

    def find_answer(self, old_basis, new_basis, new_limits, function, peaks, method):
        if method == Method.MINIMIZE:

            value_peak, value_func = self.find_minimum(function, peaks)

        else:
            value_peak, value_func = self.find_maximum(function, peaks)

        print("Значение функции", value_func)
        print("Точка", value_peak)

        point = self.get_point_answer(value_peak, old_basis, new_basis, new_limits)

        print("Значение точки", point)

        return [point, value_func]

    # TODO: реализовать методы в Solver без комментариев и репортов
    def check_function_is_limited(self, limits, function, method):
        simplex_method_solver = SimplexMethodSolver()

        basis = simplex_method_solver.solve_artificial_basis_method(copy.deepcopy(function), copy.deepcopy(limits),
                                                                    method, False)

        if basis == []:
            print("На этапе искуственного базиса не удалось подобрать оптимальный базис")
            return False

        return simplex_method_solver.solve_base_simplex_method(copy.deepcopy(function), copy.deepcopy(limits),
                                                               copy.deepcopy(basis), method, False)

    def solve(self, function, limits, method):
        Helper.print_matrix(limits)

        # Удаляем нулевые строки из матрицы, если такие есть
        limits = Helper.delete_zero_rows_from_matrix(limits)

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            report = "Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна"
            # self.report_received.emit(report) // TODO: исправить
            print(report)
            return

        if not self.check_function_is_limited(limits, function, method):
            print("Функция неограничена")  # TODO: исправить
            return

        table = []
        for i in range(0, len(limits)):
            if limits[i][-1] < 0:
                for j in range(0, len(limits[i])):
                    limits[i][j] *= -1
            if i not in pos_zero_row:
                table.append(limits[i])

        GaussMethod.implement_straight_stoke(table)

        print("После прямого хода")
        Helper.print_matrix(table)

        print("После обратного хода")

        GaussMethod.implement_reverse_stroke(table)
        Helper.print_matrix(table)

        basis = self.find_basis(table)

        print("В базисе ", basis)

        new_function = self.change_function_to_basis(function, table, basis)

        print("Новая функция", new_function)

        new_limits = self.change_limits_to_basis(table, basis)

        print("Новые ограничений")
        Helper.print_matrix(new_limits)

        new_basis = self.find_basis_to_new_system(table, basis)
        print("Базис для получившейся задачи", new_basis)

        # TODO: добавить обработкуд
        if len(new_basis) > 2:
            print("Ошибка")
            return []

        peaks = self.find_peaks(copy.deepcopy(new_limits))
        print("Вершины многоугольника")
        Helper.print_matrix(peaks)

        points = self.find_points_in_polygon(new_limits, peaks)
        print("Точки в области")
        Helper.print_matrix(points)

        answer = self.find_answer(basis, new_basis, new_limits, new_function, peaks, method)

        if not self.check_answer(answer[0], limits):
            print("Нет решения")
            return []

        return [new_function, new_limits, new_basis, peaks, points, answer]
