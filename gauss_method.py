import copy
from fractions import Fraction


class GaussMethod:
    """
    Содержит реализации прямого, обратного метода Гаусса и извлечение ответа
    """

    @staticmethod
    def solve(matrix_to_solve):
        """
        Реализует решение СЛАУ методом Гаусса
        :param matrix_to_solve: матрица
        :return: массив, соответствующий решению СЛАУ
        """
        matrix = copy.deepcopy(matrix_to_solve)
        answer = [Fraction(0, 1) for _ in range(len(matrix_to_solve[0]) - 1)]

        # Поиск позиций нулевых столбцов
        index_when_delete = []
        for i in range(len(matrix_to_solve[0]) - 1):
            is_zero_column = True
            for j in range(len(matrix_to_solve)):
                if matrix_to_solve[j][i] != 0:
                    is_zero_column = False

            if is_zero_column:
                index_when_delete.append(i)

        # Удаляем из исходной матрицы нулевые столбцы
        new_matrix = []
        for i in range(len(matrix)):
            line = []
            for j in range(len(matrix[0])):
                if j not in index_when_delete:
                    line.append(matrix[i][j])
            new_matrix.append(line)

        GaussMethod.implement_straight_stoke(new_matrix)
        GaussMethod.implement_reverse_stroke(new_matrix)
        solution = GaussMethod.__get_answer(new_matrix)

        if len(solution) < 2:
            return []

        for i in range(len(answer)):
            if i not in index_when_delete:
                value = solution[0]
                del solution[0]
                print(value)
                answer[i] = value

        print(answer)
        return answer

    @staticmethod
    def __get_answer(matrix):
        """
        Возвращает ответ СЛАУ
        :param matrix: матрица
        """
        answer = []
        for i in range(0, len(matrix)):
            cnt = 0
            for j in range(0, len(matrix[0]) - 1):
                if matrix[i][j] != 0:
                    cnt += 1

            if cnt > 1:
                return []

            answer.append(matrix[i][-1])
        return answer

    @staticmethod
    def implement_straight_stoke(matrix):
        """
        Реализует прямой ход метода Гаусса
        :param matrix: матрица
        """
        for i in range(len(matrix)):

            if i >= len(matrix[0]):
                continue

            support_element = matrix[i][i]

            for j in range(i + 1, len(matrix)):
                if abs(matrix[j][i]) > abs(support_element):
                    support_element = matrix[j][i]
                    matrix[i], matrix[j] = matrix[j], matrix[i]

            if support_element.numerator == 0:
                continue

            for j in range(len(matrix[i])):
                matrix[i][j] /= support_element

            for j in range(i + 1, len(matrix)):
                if matrix[j][i].numerator == 0:
                    continue
                multiplier = matrix[j][i] / matrix[i][i]
                for k in range(0, len(matrix[0])):
                    matrix[j][k] = matrix[j][k] - multiplier * matrix[i][k]

    @staticmethod
    def implement_reverse_stroke(matrix):
        """
        Реализует обратный ход метода Гаусса
        :param matrix: матрица
        """
        for i in range(len(matrix) - 1, 0, -1):
            if i >= len(matrix[0]):
                continue

            support_element = matrix[i][i]

            if support_element.numerator == 0:
                continue

            for j in range(0, len(matrix[0])):
                matrix[i][j] = matrix[i][j] / support_element

            for j in range(i - 1, -1, -1):
                if matrix[j][i].numerator == 0:
                    continue
                multiplier = matrix[j][i] / matrix[i][i]
                for k in range(0, len(matrix[0])):
                    matrix[j][k] = matrix[j][k] - multiplier * matrix[i][k]
