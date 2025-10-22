from fractions import Fraction


class GaussMethod:

    # TODO: ПЕРЕДЕЛАТЬ ТАК ЧТОБЫ ОНА БРАЛА  И ДЕЛАЛА КОПИЮ МАССИВА

    @staticmethod
    def solve(matrix_to_solve):

        matrix = []
        for i in range(len(matrix_to_solve)):
            line = []
            for j in range(len(matrix_to_solve[0])):
                line.append(matrix_to_solve[i][j])
            matrix.append(line)

        answer = [Fraction(0, 1) for _ in range(len(matrix_to_solve[0]) - 1)]

        index_when_delete = []

        for i in range(len(matrix_to_solve[0]) - 1):
            is_zero_column = True
            for j in range(len(matrix_to_solve)):
                if matrix_to_solve[j][i] != 0:
                    is_zero_column = False

            if is_zero_column:
                print("полностью нулевой столбец (переменная)", i)
                # удаляем этот нулевой столбец
                index_when_delete.append(i)

        new_matrix = []
        for i in range(len(matrix)):
            line = []
            for j in range(len(matrix[0])):
                if j not in index_when_delete:
                    line.append(matrix[i][j])
            new_matrix.append(line)

        print("после удаления")
        print(new_matrix)

        GaussMethod.implement_straight_stoke(new_matrix)

        GaussMethod.print_matrix(new_matrix)

        GaussMethod.implement_reverse_stroke(new_matrix)

        GaussMethod.print_matrix(new_matrix)

        solution = GaussMethod.__get_answer(new_matrix)
        print("solution ", solution)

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
        for i in range(len(matrix)):

            if i >= len(matrix[0]):
                continue

            pivot = matrix[i][i]

            for j in range(i + 1, len(matrix)):
                if abs(matrix[j][i]) > abs(pivot):
                    pivot = matrix[j][i]
                    matrix[i], matrix[j] = matrix[j], matrix[i]

            if pivot.numerator == 0:
                continue

            for j in range(len(matrix[i])):
                matrix[i][j] /= pivot

            for j in range(i + 1, len(matrix)):
                if matrix[j][i].numerator == 0:
                    continue
                multiplier = matrix[j][i] / matrix[i][i]
                for k in range(0, len(matrix[0])):
                    matrix[j][k] = matrix[j][k] - multiplier * matrix[i][k]

    @staticmethod
    def implement_reverse_stroke(matrix):
        for i in range(len(matrix) - 1, 0, -1):
            if i >= len(matrix[0]):
                continue

            pivot = matrix[i][i]

            if pivot.numerator == 0:
                continue

            for j in range(0, len(matrix[0])):
                matrix[i][j] = matrix[i][j] / pivot

            for j in range(i - 1, -1, -1):
                if matrix[j][i].numerator == 0:
                    continue
                multiplier = matrix[j][i] / matrix[i][i]
                for k in range(0, len(matrix[0])):
                    matrix[j][k] = matrix[j][k] - multiplier * matrix[i][k]

    @staticmethod
    def print_matrix(matrix):
        for i in range(0, len(matrix)):
            for j in range(0, len(matrix[0])):
                print(str(matrix[i][j]), sep=" ", end=" ")
            print()
        print("\n\n\n")