import copy
import itertools

from PySide6.QtCore import Signal, QObject

from backend.supporting_functions import Helper
from method import Method
from fractions import Fraction

MAXIMUM_NUMBER_OF_ITERATION = 10000


# TODO: изменить обработку is_need_to_report
class SimplexMethodSolver(QObject):
    """
    Класс, предназаченный для решения задач минимизиации / максимизации целевой функции классическим симплекс методом
    и подбора опорного плана методом искуственного базиса
    """

    report_received = Signal(str)
    support_simplex_table_received = Signal(list, list)
    basis_found_in_artificial_method = Signal(list)
    simplex_table_to_a_new_step_received = Signal(list, list)
    basis_found_in_move_simplex_method = Signal(int, int)
    answer_on_simplex_method_received = Signal(list, Fraction)
    start_table_received = Signal(list)

    def __init__(self):
        super().__init__()

    @staticmethod
    def print_simplex_table(table):
        """
        Реализует вывод симлпекс-таблицы в консоль
        :param table: симплекс-таблица
        """
        print("===")
        for i in range(len(table)):
            if i >= len(table):
                continue
            for j in range(len(table[i])):
                print(table[i][j], sep="        ", end="        ")
            print()

    @staticmethod
    def get_point_answer(simplex_table, basis):
        """
        Возвращает точку, в которой целевая функция принимает максимум / минимум
        :param simplex_table симплекс-таблица
        :param basis: базис
        """
        point = [0 for _ in range(len(simplex_table[0]) - 1)]
        for i in range(len(simplex_table) - 1):
            if i < len(basis):
                point[basis[i]] = simplex_table[i][-1]
        return point

    @staticmethod
    def get_function_answer(simplex_table, method):
        """
        Возвращает значение функции (минимум или максимум)
        :param simplex_table: симплекс-таблица
        :param method: метод (минимизировать / максимизировать)
        """
        value_function = simplex_table[-1][-1]
        if method == Method.MINIMIZE:
            value_function *= -1
        return value_function

    @staticmethod
    def print_answer(point, value_function):
        """
        Реализует вывод ответа на исходную задачу в консоль
        :param point: точка, в которой функция достигает минимум/максимум
        :param value_function: значение функции
        """
        for i in range(len(point)):
            print(f"x{i + 1} = {point[i]}")
        print(f"f = {value_function}")

    @staticmethod
    def go_to_base(basis, simplex_table):
        """
        Реализует переход симлпекс-таблицы к новому базису
        :param basis: базис
        :param simplex_table: симплекс-таблица
        :return: симлпекс таблицу, либо пустой массив, если не удалось осуществить переход
        """

        is_ok_operation = False
        copy_simplex_table = copy.deepcopy(simplex_table)
        tmp_basis = copy.deepcopy(basis)

        for permutation_basis in itertools.permutations(sorted(basis)):
            copy_simplex_table = copy.deepcopy(simplex_table)
            used_rows = []

            for basis_column in permutation_basis:
                basis_row = -1

                if basis_column >= len(copy_simplex_table[0]):
                    continue

                for i in range(len(copy_simplex_table) - 1):
                    if i not in used_rows and copy_simplex_table[i][basis_column] != 0:
                        # Нашли значение строки, соответствующей базисной переменной - столбцу в таблице
                        used_rows.append(i)
                        basis_row = i
                        break

                if basis_row == -1:
                    print(f"Не удалось свести задачу к базису: {permutation_basis}")
                    continue

                # Получаем значение опорного элемента
                supporting_element = copy_simplex_table[basis_row][basis_column]

                # Делим все элементы в опорной строке на значение опорного элемента
                for j in range(len(copy_simplex_table[0])):
                    copy_simplex_table[basis_row][j] = copy_simplex_table[basis_row][j] / supporting_element

                # Вычитаем опорную строку из всех предыдущих строк
                for prev_row in range(0, basis_row):
                    supporting_element = copy_simplex_table[prev_row][basis_column] / copy_simplex_table[basis_row][
                        basis_column]
                    for j in range(0, len(copy_simplex_table[0])):
                        copy_simplex_table[prev_row][j] = copy_simplex_table[prev_row][j] - supporting_element * \
                                                          copy_simplex_table[basis_row][
                                                              j]

                # Вычитаем опорную строку из всех последующих строк
                for next_row in range(basis_row + 1, len(copy_simplex_table)):
                    supporting_element = copy_simplex_table[next_row][basis_column] / copy_simplex_table[basis_row][
                        basis_column]
                    for j in range(0, len(copy_simplex_table[0])):
                        copy_simplex_table[next_row][j] = copy_simplex_table[next_row][j] - supporting_element * \
                                                          copy_simplex_table[basis_row][
                                                              j]

            tmp_basis = permutation_basis
            is_ok_operation = True
            break

        # Проверка, что базис соответствует действительному
        real_basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(copy_simplex_table, tmp_basis)

        if len(real_basis) != len(tmp_basis):
            print("Базис не соответствует действительному")
            return []

        if is_ok_operation:
            print("Получилось перейти к базису", tmp_basis)
            return copy_simplex_table

        return []

    @staticmethod
    def get_basis_simplex_table_in_the_right_order(simplex_table, current_basis):
        """
        Возвращает базис симплекс-таблицы, основываясь на значении переданного базиса, в правильном порядке,
        соответствующем симплекс-таблице
        :param simplex_table: симплекс-таблица
        :param current_basis: текущий базис
        """

        basis = []
        for i in range(0, len(simplex_table) - 1):
            if len(basis) == len(current_basis):
                break

            for j in range(0, len(simplex_table[i]) - 1):
                if simplex_table[i][j] == 1:
                    is_only_zero_column = True

                    for prev_row in range(0, i):
                        if simplex_table[prev_row][j] != 0:
                            is_only_zero_column = False

                    for next_row in range(i + 1, len(simplex_table)):
                        if simplex_table[next_row][j] != 0:
                            is_only_zero_column = False

                    if is_only_zero_column and j in current_basis:
                        basis.append(j)

        return basis

    @staticmethod
    def interactive_simplex_method(simplex_table):
        """
        Интерактивный симплекс-метод (взаимодействие с пользователем)
        :param simplex_table: симплекс-таблица
        """
        while True:
            basis = [int(x) - 1 for x in input("Введите базис: ").split()]
            copy_simplex_table = copy.deepcopy(simplex_table)
            copy_simplex_table = SimplexMethodSolver.go_to_base(basis, copy_simplex_table)
            real_basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(copy_simplex_table, basis)
            print("Перешли к базису", real_basis)

            if copy_simplex_table == []:
                return

            SimplexMethodSolver.print_simplex_table(copy_simplex_table)

    def check_simplex_method_is_finished(self, simplex_table, basis, is_need_to_report=True):
        """
        Реализует проверку корректности финальной таблицы, когда решение закончено
        :param simplex_table: симплекс-таблица
        :param basis: базис
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        :return: пустой массив, если задача некорректна, иначе массив, содержащий базис и симплекс-таблицу
        """
        # Проверяем наличие отрицательных свободных коэффициентов в симплекс-таблице
        for i in range(0, len(simplex_table) - 1):
            if simplex_table[i][-1] < 0:
                report = "В ходе решения получился отрицательный свободный член. Возможно, подобран неверный базис."

                if is_need_to_report:
                    self.report_received.emit(report)

                report = "Попробуем заменить переменную, при которой отрицательный свободный член на другую"

                if is_need_to_report:
                    self.report_received.emit(report)

                for j in range(0, len(simplex_table[i]) - 1):
                    if simplex_table[i][j] != 0:
                        new_basis = copy.deepcopy(basis)
                        new_basis[i] = j
                        new_simplex_table = self.go_to_base(new_basis, simplex_table)

                        if new_simplex_table != [] and new_simplex_table[i][-1] > 0:
                            simplex_table = copy.deepcopy(new_simplex_table)
                            basis = copy.deepcopy(new_basis)
                            basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(simplex_table, basis)

                            if is_need_to_report:
                                self.simplex_table_to_a_new_step_received.emit(simplex_table, basis)

                            break

                if simplex_table[i][-1] < 0:
                    report = "В таблице остался свободный отрицательный член. Функция неограничена"

                    if is_need_to_report:
                        self.report_received.emit(report)

                    return []

        # Проверяем наличие отрицательных коэффициентов в функции
        pos_negative_variables = []
        for i in range(0, len(simplex_table[-1]) - 1):
            if simplex_table[-1][i] < 0:
                pos_negative_variables.append(i)
                break

        # Отрицательных коэффициентов в функции нет => задача завершена
        if not pos_negative_variables:
            # симплекс метод закончен
            return [True, basis, simplex_table]

        return []

    def move_simplex_method(self, basis, simplex_table, used_basis, is_need_to_report=True):
        """
        Реализует шаг симплекс-метода
        :param basis: базис
        :param simplex_table: симплекс-таблица
        :param used_basis: использованные ранее базисы (неоптимальные)
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        :return: пустой массив, если не удалось совершить ход; [True], если задача завершена;
        [False, basis, copy_simplex_table], если требуется следующий шаг, либо проверка, что задача завершена
        """

        result_check = self.check_simplex_method_is_finished(simplex_table, basis)

        if result_check != []:
            return result_check

        # Проверяем наличие отрицательных свободных коэффициентов в симплекс-таблице
        for i in range(0, len(simplex_table) - 1):
            if simplex_table[i][-1] < 0:
                report = "В ходе решения получился отрицательный свободный член. Возможно, подобран неверный базис."

                if is_need_to_report:
                    self.report_received.emit(report)

                report = "Попробуем заменить переменную, при которой отрицательный свободный член на другую"

                if is_need_to_report:
                    self.report_received.emit(report)

                for j in range(0, len(simplex_table[i]) - 1):
                    if simplex_table[i][j] != 0:
                        new_basis = copy.deepcopy(basis)
                        new_basis[i] = j
                        new_simplex_table = self.go_to_base(new_basis, simplex_table)

                        if new_simplex_table != [] and new_simplex_table[i][-1] > 0:
                            simplex_table = copy.deepcopy(new_simplex_table)
                            basis = copy.deepcopy(new_basis)
                            basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(simplex_table, basis)

                            if is_need_to_report:
                                self.simplex_table_to_a_new_step_received.emit(simplex_table, basis)

                            break

                if simplex_table[i][-1] < 0:
                    report = "В таблице остался свободный отрицательный член. Функция неограничена"

                    if is_need_to_report:
                        self.report_received.emit(report)

                    return []

        # Проверяем наличие отрицательных коэффициентов в функции
        pos_negative_variables = []
        for i in range(0, len(simplex_table[-1]) - 1):
            if simplex_table[-1][i] < 0:
                pos_negative_variables.append(i)
                break

        # Отрицательных коэффициентов в функции нет => задача завершена
        if not pos_negative_variables:
            # симплекс метод закончен
            return [True, basis, simplex_table]

        # Отрицательные коэффициенты в функции есть => для всех столбцов-переменных подбираем переменную,
        # вместо которой она войдет в базис
        negative_index_column_with_in_basis = []
        for j in range(len(simplex_table[-1]) - 1):
            if simplex_table[-1][j] < 0:
                # Коэффициент функции отрицателен => ищем все отношения (свободный член / столбец-переменная)
                ratio = []
                for i in range(0, len(simplex_table) - 1):
                    if simplex_table[i][j] > 0 and simplex_table[i][-1] >= 0:
                        ratio.append(simplex_table[i][-1] / simplex_table[i][j])

                # Отношения не получены, так как строках не было положительных элементов => продолжаем
                # поиск по другим отрицательным коэффициентам
                if not ratio:
                    continue

                ratio = sorted(ratio)
                # Берем минимальное значение отношений, т.к. оно соответствует строке-переменной, которая выйдет из базиса
                minimum_ratio = ratio[0]

                # Ищем индекс строки-переменной, которая выйдет из базиса
                out_basis = -1
                for i in range(0, len(simplex_table) - 1):
                    if simplex_table[i][j] == 0:
                        continue

                    current_ratio = simplex_table[i][-1] / simplex_table[i][j]
                    if current_ratio == minimum_ratio:
                        # Найдена строка, соответствующая переменной, которая выйдет из базиса => переходим к новому базису
                        tmp_basis = copy.deepcopy(basis)
                        tmp_basis[i] = j
                        # Проверяем, что ранее не было перехода к этому же базису
                        basis_is_used = False
                        for used_later_basis in used_basis:
                            if sorted(used_later_basis) == sorted(tmp_basis):
                                basis_is_used = True
                                break

                        # Ранее данный базис не рассматривался => индекс строки-переменной соответствует той,
                        # что должна выйти из базиса
                        if not basis_is_used:
                            out_basis = i

                # Нашли переменную, которая должна выйти из базиса => добавляем индекс отрицательного столбца-переменной
                # (войдет в базис), переменную, которая выйдет из базиса и само значение
                # отрицательного коэффициента в массив
                if out_basis != -1:
                    negative_index_column_with_in_basis.append([j, out_basis, simplex_table[-1][j]])

        # Не найдено для отрицательных столбцов переменных, которые выйдут из базиса => завершение задачи
        if not negative_index_column_with_in_basis:
            report = "В ходе решения не удалось найти для отрицательного столбца новую переменную, вместо которой она войдет в базис"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return []

        # Сортируем массив (индекс переменной которая войдет в базис, индекс переменной которая выйдет из базиса,
        # значение коэффициента) по значению отрицательного коэффициента
        negative_columns_with_in_basis = sorted(negative_index_column_with_in_basis, key=lambda n: n[2])

        # Попробуем для каждой найденной переменной переход в базис

        for x in range(len(negative_columns_with_in_basis)):
            tmp_basis = copy.deepcopy(basis)
            tmp_table = copy.deepcopy(simplex_table)

            # В качестве столбца-переменной, которая войдет в базис, выбираем тот, у которого коэффициент наименьший
            in_basis = negative_columns_with_in_basis[x][0]
            out_basis = negative_columns_with_in_basis[x][1]

            # Переходим к новому базису
            tmp_basis[out_basis] = in_basis

            print("Попытка перейти к базису", tmp_basis)
            print(negative_index_column_with_in_basis[x])

            copy_simplex_table = SimplexMethodSolver.go_to_base(tmp_basis, tmp_table)

            # Не удалось осуществить переход к новому базису => ход завершен
            if copy_simplex_table == []:
                continue

            if is_need_to_report:
                self.basis_found_in_move_simplex_method.emit(out_basis, in_basis)
            print("Перешли к базиcy", tmp_basis)

            # В процессе перехода к новому базису, порядок может не соответствоть ожидаемому,
            # поэтому меняем значение базиса (в правильном порядке, соответсвующем таблице)
            real_basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(copy_simplex_table, tmp_basis)
            basis = real_basis

            # Ход завершен => возвращаем то, что задача еще не завершена, базис и симплекс-таблицу
            return [False, basis, copy_simplex_table]

        return []

    def implement_base_simplex_move_with_select_basis(self, new_basis, simplex_table, used_basis, method):
        """
        Реализует переход к переданному базису
        :param new_basis: новый базис
        :param simplex_table: симплекс-таблица
        :param used_basis: список использованных ранее базисов
        :param method: метод (минимизировать, максимизировать)
        :return пустой массив, если задача некорректна, False первый аргуменом, если задача ещё требует решения,
        True, если задача завершена, а также базис, таблицу и использованные базисы
        """
        if len(new_basis) != len(set(new_basis)):
            self.simplex_table_to_a_new_step_received.emit(simplex_table, new_basis)
            report = "Передан некорректный базис. В базис должны входить уникальные переменные"
            self.report_received.emit(report)
            return [False, new_basis, simplex_table, used_basis]

        tmp_basis = copy.deepcopy(new_basis)
        tmp_table = copy.deepcopy(simplex_table)

        copy_simplex_table = SimplexMethodSolver.go_to_base(tmp_basis, tmp_table)

        # Не удалось осуществить переход к новому базису => ход завершен
        if copy_simplex_table == []:
            self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, tmp_basis)
            self.report_received.emit("Не удалось перейти к базису")
            return [False, tmp_basis, copy_simplex_table, used_basis]

        # В процессе перехода к новому базису, порядок может не соответствоть ожидаемому,
        # поэтому меняем значение базиса (в правильном порядке, соответсвующем таблице)
        real_basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(copy_simplex_table, tmp_basis)
        basis = real_basis

        # Проверяем наличие отрицательных свободных коэффициентов в симплекс-таблице
        for i in range(0, len(simplex_table) - 1):
            if copy_simplex_table[i][-1] < 0:
                self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, tmp_basis)
                report = "В ходе решения получился отрицательный свободный член. Возможно, подобран неверный базис."
                self.report_received.emit(report)
                return [False, tmp_basis, copy_simplex_table, used_basis]

        ## Проверяем завершен ход или нет
        result_check = self.check_simplex_method_is_finished(copy_simplex_table, basis)

        self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, basis)

        if result_check == []:
            return [False, basis, copy_simplex_table, used_basis]

        point = SimplexMethodSolver.get_point_answer(copy_simplex_table, basis)
        value_function = SimplexMethodSolver.get_function_answer(copy_simplex_table, method)
        self.answer_on_simplex_method_received.emit(point, value_function)
        SimplexMethodSolver.print_answer(point, value_function)

        return basis

    def implement_artificial_simplex_move_with_select_basis(self, new_basis, simplex_table, used_basis,
                                                            start_simplex_table):
        """
        Реализует решения задачи методом искусственного базиса с выбранным базисом
        :param new_basis: новый базис
        :param simplex_table: симплекс-таблица
        :param used_basis: использованные базисы
        :param start_simplex_table: исходная симлпекс-таблица
        :return пустой массив, если задача некорректна, False первый аргуменом, если задача ещё требует решения,
        True, если задача завершена, а также базис, таблицу и использованные базисы
        """

        if len(new_basis) != len(set(new_basis)):
            self.simplex_table_to_a_new_step_received.emit(simplex_table, new_basis)
            report = "Передан некорректный базис. В базис должны входить уникальные переменные"
            self.report_received.emit(report)
            return [False, new_basis, simplex_table, used_basis]

        tmp_basis = copy.deepcopy(new_basis)
        tmp_table = copy.deepcopy(simplex_table)

        copy_simplex_table = SimplexMethodSolver.go_to_base(tmp_basis, tmp_table)

        # Не удалось осуществить переход к новому базису => ход завершен
        if copy_simplex_table == []:
            self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, tmp_basis)
            self.report_received.emit("Не удалось перейти к базису")
            return [False, tmp_basis, copy_simplex_table, used_basis]

        # В процессе перехода к новому базису, порядок может не соответствоть ожидаемому,
        # поэтому меняем значение базиса (в правильном порядке, соответсвующем таблице)
        real_basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(copy_simplex_table, tmp_basis)
        basis = real_basis

        # Проверяем наличие отрицательных свободных коэффициентов в симплекс-таблице
        for i in range(0, len(simplex_table) - 1):
            if copy_simplex_table[i][-1] < 0:
                self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, tmp_basis)
                report = "В ходе решения получился отрицательный свободный член. Возможно, подобран неверный базис."
                self.report_received.emit(report)
                return [False, tmp_basis, copy_simplex_table, used_basis]

        ## Проверяем завершен ход или нет
        result_check = self.check_simplex_method_is_finished(copy_simplex_table, basis)

        self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, basis)

        if result_check == []:
            return [False, basis, copy_simplex_table, used_basis]

        print(f"Подобран оптимальный базис: {basis}")

        # Проверка: после основного цикла симплекс метода в базисе не осталось искуственных переменных
        for i in range(0, len(basis)):
            if i >= len(basis):
                continue

            if basis[i] >= len(start_simplex_table[0]) - 1:
                report = f"Базис содержит искуственную переменную: {basis[i] + 1}"
                self.report_received.emit(report)
                print(report)
                return [False, basis, copy_simplex_table, used_basis]

        # Проверяем значение функции, получившееся в результате метода искуственного базиса
        if copy_simplex_table[-1][-1] < 0:
            # Значение функции отрицательно => функция неограничена
            report = "Функция неограничена"
            self.report_received.emit(report)
            print(report)
            return [False, basis, copy_simplex_table, used_basis]
        elif copy_simplex_table[-1][-1] > 0:
            # Значение функции положительно => исходная система несовместна
            report = "Система несовместна"
            self.report_received.emit(report)
            print(report)
            return [False, basis, copy_simplex_table, used_basis]

        # Получаем точку, соответствующую найденному базису
        point = [Fraction(0, 1) for _ in range(len(start_simplex_table[0]) - 1)]
        for i in range(len(copy_simplex_table) - 1):
            point[basis[i]] = copy_simplex_table[i][-1]

        self.basis_found_in_artificial_method.emit(point)
        return [True, basis]

    def implement_simplex_move_with_select_basis(self, new_basis, simplex_table, used_basis, method):
        """
        Реализует шаг симплекс метода классическим способом с выбранным базисом
        :param new_basis: выбранный новый базис
        :param simplex_table: симплекс-таблица
        :param used_basis: список использованных базисов
        :param method: метод (минимизировать, максимизировать)
        :return пустой массив, если задача некорректна, False первый аргуменом, если задача ещё требует решения,
        True, если задача завершена, а также базис, таблицу и использованные базисы
        """
        if len(new_basis) != len(set(new_basis)):
            self.simplex_table_to_a_new_step_received.emit(simplex_table, new_basis)
            report = "Передан некорректный базис. В базис должны входить уникальные переменные"
            self.report_received.emit(report)
            return [False, new_basis, simplex_table, used_basis]

        tmp_basis = copy.deepcopy(new_basis)
        tmp_table = copy.deepcopy(simplex_table)

        copy_simplex_table = SimplexMethodSolver.go_to_base(tmp_basis, tmp_table)

        # Не удалось осуществить переход к новому базису => ход завершен
        if copy_simplex_table == []:
            self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, tmp_basis)
            self.report_received.emit("Не удалось перейти к базису")
            return [False, tmp_basis, copy_simplex_table, used_basis]

        # В процессе перехода к новому базису, порядок может не соответствоть ожидаемому,
        # поэтому меняем значение базиса (в правильном порядке, соответсвующем таблице)
        real_basis = SimplexMethodSolver.get_basis_simplex_table_in_the_right_order(copy_simplex_table, tmp_basis)
        basis = real_basis

        # Проверяем наличие отрицательных свободных коэффициентов в симплекс-таблице
        for i in range(0, len(simplex_table) - 1):
            if copy_simplex_table[i][-1] < 0:
                self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, tmp_basis)
                report = "В ходе решения получился отрицательный свободный член. Возможно, подобран неверный базис."
                self.report_received.emit(report)
                return [False, tmp_basis, copy_simplex_table, used_basis]

        ## Проверяем завершен ход или нет
        result_check = self.check_simplex_method_is_finished(copy_simplex_table, basis)

        self.simplex_table_to_a_new_step_received.emit(copy_simplex_table, basis)

        if result_check == []:
            return [False, basis, copy_simplex_table, used_basis]

        print(f"Подобран оптимальный базис: {basis}")

        # Проверяем значение функции, получившееся в результате метода искуственного базиса
        if copy_simplex_table[-1][-1] < 0:
            # Значение функции отрицательно => функция неограничена
            report = "Функция неограничена"
            self.report_received.emit(report)
            print(report)
            return [False, basis, copy_simplex_table, used_basis]
        elif copy_simplex_table[-1][-1] > 0:
            # Значение функции положительно => исходная система несовместна
            report = "Система несовместна"
            self.report_received.emit(report)
            print(report)
            return [False, basis, copy_simplex_table, used_basis]

        point = SimplexMethodSolver.get_point_answer(simplex_table, basis)
        value_function = SimplexMethodSolver.get_function_answer(simplex_table, method)
        self.answer_on_simplex_method_received.emit(point, value_function)
        SimplexMethodSolver.print_answer(point, value_function)
        return basis

    def implement_simplex_move(self, basis, simplex_table, basis_that_used=None, is_need_to_report=True):
        """
        Реализует шаг симплекс метода
        :param basis: базис
        :param simplex_table: симплекс-таблица
        :param basis_that_used: список использованных базисов
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        :return:
        """
        used_basis = copy.deepcopy(basis_that_used)

        result_move = self.move_simplex_method(basis, simplex_table, used_basis, is_need_to_report=is_need_to_report)

        if result_move == []:

            if is_need_to_report:
                self.simplex_table_to_a_new_step_received.emit(simplex_table, basis)

            return []

        basis = result_move[1]
        copy_basis = copy.deepcopy(basis)
        used_basis.append(copy_basis)
        simplex_table = result_move[2]

        print("Текущий базис", basis)

        if result_move[0]:
            print(f"Подобран оптимальный базис: {basis}")
            return [True, basis, simplex_table, used_basis]

        if not isinstance(simplex_table, list):
            return []

        SimplexMethodSolver.print_simplex_table(simplex_table)

        if is_need_to_report:
            self.simplex_table_to_a_new_step_received.emit(simplex_table, basis)

        result_check = self.check_simplex_method_is_finished(simplex_table, basis, is_need_to_report=True)

        if result_check != []:
            print(f"Подобран оптимальный базис: {basis}")
            return [True, basis, simplex_table, used_basis]

        return [False, basis, simplex_table, used_basis]

    def run_the_simplex_method_cycle(self, basis, simplex_table, basis_that_used=None, is_need_to_report=True):
        """
        Реализует выполнение итераций симплекс-метода
        :param basis: базис
        :param simplex_table: симплекс-таблица
        :param basis_that_used: список использованных базисов
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        :return: пустой список, если решение не было закончено, иначе список, содержащий базис и симлпекс-таблицу
        """
        if basis_that_used is None:
            basis_that_used = []
        basis_optimal_selected = False
        used_basis = copy.deepcopy(basis_that_used)

        print("Исходный базис", basis)

        for i in range(1, MAXIMUM_NUMBER_OF_ITERATION):
            print("Шаг симплекс метода", i)

            result_implement_simplex_method = self.implement_simplex_move(basis, simplex_table, used_basis,
                                                                          is_need_to_report=is_need_to_report)

            if result_implement_simplex_method == []:
                break

            basis = copy.deepcopy(result_implement_simplex_method[1])
            simplex_table = copy.deepcopy(result_implement_simplex_method[2])
            used_basis = copy.deepcopy(result_implement_simplex_method[3])

            if result_implement_simplex_method[0]:
                basis_optimal_selected = True
                break

        if basis_optimal_selected:
            return [True, basis, simplex_table]

        return []

    def solve_base_simplex_method(self, function, limits, basis, method, is_need_to_report=True):
        """
        Реализует решение классического симплекс метода
        :param function: коэффициенты целевой функции
        :param limits: массив ограничений
        :param basis: базис
        :param method: метод (минимизировать / максимизировать)
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        """
        # Задача максимизации -> приводим её к зададаче минимизации
        if method == Method.MAXIMIZE:
            for i in range(0, len(function)):
                function[i] *= -1

        # Удаляем нулевые строки из матрицы, если такие есть
        limits = Helper.delete_zero_rows_from_matrix(limits)

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            report = "Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return False

        if rank_matrix != len(basis):
            report = "Базис не соответсвует количеству ограничений"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return False

        # Формируем таблицу для исходной задачи
        simplex_table = SimplexMethodSolver.create_simplex_table(function, limits, pos_zero_row)
        print("Исходная задача")
        SimplexMethodSolver.print_simplex_table(simplex_table)

        if len(basis) != len(set(basis)):

            if is_need_to_report:
                self.simplex_table_to_a_new_step_received.emit(simplex_table, basis)

            report = "Передан некорректный базис. В базис должны входить уникальные переменные"

            if is_need_to_report:
                self.report_received.emit(report)

            return False

        simplex_table = self.go_to_base(basis, simplex_table)
        if not simplex_table:
            report = "Не удалось перейти к переданному базису"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return False

        basis = self.get_basis_simplex_table_in_the_right_order(simplex_table, basis)

        if is_need_to_report:
            self.simplex_table_to_a_new_step_received.emit(simplex_table, basis)

        result_simplex_cycle = self.run_the_simplex_method_cycle(basis, simplex_table, [copy.deepcopy(basis)],
                                                                 is_need_to_report=is_need_to_report)

        if not result_simplex_cycle:
            report = "Функция неограничена"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return False

        basis = result_simplex_cycle[1]
        simplex_table = result_simplex_cycle[2]

        point = SimplexMethodSolver.get_point_answer(simplex_table, basis)
        value_function = SimplexMethodSolver.get_function_answer(simplex_table, method)

        if is_need_to_report:
            self.answer_on_simplex_method_received.emit(point, value_function)

        SimplexMethodSolver.print_answer(point, value_function)
        return True

    @staticmethod
    def create_simplex_table(function, limits, pos_zero_row=None):
        """
        Реализует создание симплекс-таблицы
        :param function: функция
        :param limits: массив ограничений
        :param pos_zero_row: позиции нулевых строк в массиве ограничений
        :return: симплекс-таблица
        """
        if pos_zero_row is None:
            pos_zero_row = []
        simplex_table = []
        for i in range(0, len(limits)):
            if limits[i][-1] < 0:
                for j in range(0, len(limits[i])):
                    limits[i][j] *= -1

            if i not in pos_zero_row:
                simplex_table.append(limits[i])

        simplex_table.append(function)
        return simplex_table

    @staticmethod
    def create_supporting_simplex_table(limits, pos_zero_row, basis, count_variables):
        """
        Реализует создание вспомогательной симплекс-таблицы
        :param limits: список ограничений
        :param pos_zero_row: позиции нулевых строк в массиве ограничений
        :param basis: базис
        :param count_variables: количество переменных
        :return: симплекс-таблица
        """
        new_limits = []
        for i in range(0, len(limits)):
            new_limit = [Fraction(0, 1) for i in range(count_variables + 1)]

            if i < len(basis):
                new_limit[basis[i]] = Fraction(1, 1)

            for j in range(len(limits[0]) - 1):
                new_limit[j] = limits[i][j]
            new_limit[-1] = limits[i][-1]

            if i not in pos_zero_row:
                new_limits.append(new_limit)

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

        return supporting_simplex_table

    def solve_artificial_basis_method_step_by_step(self, function, limits, method):
        """
        Реализует решение задачи методом искуственного базиса пошагово
        :param function: целевая функция
        :param limits: список ограничений
        :param method: метод (минимизировать, максимизировать)
        :return: всегда возвращает пустой список
        """
        print("Пошаговое решение метода искуственного базиса")

        # Задача максимизации -> приводим её к зададаче минимизации
        if method == Method.MAXIMIZE:
            for i in range(0, len(function)):
                function[i] *= -1

        # Удаляем нулевые строки из матрицы, если такие есть
        limits = Helper.delete_zero_rows_from_matrix(limits)

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        if not limits:
            report = "В ходе решения не осталось уникальных ограничений. Не удалось решить задачу"
            self.report_received.emit(report)
            print(report)
            return []

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            report = "Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна"
            self.report_received.emit(report)
            print(report)
            return []

        # Формируем таблицу для исходной задачи
        simplex_table = SimplexMethodSolver.create_simplex_table(function, limits, pos_zero_row)
        print("Исходная задача")
        SimplexMethodSolver.print_simplex_table(simplex_table)
        self.start_table_received.emit(copy.deepcopy(simplex_table))

        # Формируем таблицу для вспомогательной задачи
        count_variables = len(function) + rank_matrix - 1
        basis = [i for i in range(len(function) - 1, count_variables)]
        supporting_simplex_table = SimplexMethodSolver.create_supporting_simplex_table(limits, pos_zero_row, basis,
                                                                                       count_variables)
        print("Вспомогательная задача")
        SimplexMethodSolver.print_simplex_table(supporting_simplex_table)
        self.support_simplex_table_received.emit(supporting_simplex_table, basis)

        return basis

    def solve_simplex_method_step_by_step(self, function, limits, method, basis, used_basis):
        """
        Реализует решение задачи классическим симплекс-методом пошагово
        :param function: целевая функция
        :param limits: список ограничений
        :param method: метод (минимизировать, максимизировать)
        :param basis: базис
        :param used_basis: список использованных базисов
        """
        # Задача максимизации -> приводим её к зададаче минимизации
        if method == Method.MAXIMIZE:
            for i in range(0, len(function)):
                function[i] *= -1

        # Удаляем нулевые строки из матрицы, если такие есть
        limits = Helper.delete_zero_rows_from_matrix(limits)

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            report = "Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна"
            self.report_received.emit(report)
            print(report)
            return

        if rank_matrix != len(basis):
            report = "Базис не соответсвует количеству ограничений"
            self.report_received.emit(report)
            print(report)
            return

        # Формируем таблицу для исходной задачи
        simplex_table = SimplexMethodSolver.create_simplex_table(function, limits, pos_zero_row)
        print("Исходная задача")
        SimplexMethodSolver.print_simplex_table(simplex_table)

        if len(basis) != len(set(basis)):
            self.simplex_table_to_a_new_step_received.emit(simplex_table, basis)
            report = "Передан некорректный базис. В базис должны входить уникальные переменные"
            self.report_received.emit(report)
            return

        simplex_table = self.go_to_base(basis, simplex_table)
        if not simplex_table:
            report = "Не удалось перейти к переданному базису"
            self.report_received.emit(report)
            print(report)
            return

        self.implement_base_simplex_move_with_select_basis(basis, simplex_table, used_basis, method)

    def check_answer_to_base_simplex_method(self, result_simplex_cycle, method, is_need_to_report=True):
        """
        Реализует проверку ответа при завершении итераций на классическом симплекс-методе
        :param result_simplex_cycle: результат (базис, симплекс-таблица)
        :param method: метод (минизировать, максимизировать)
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        :return: пустой список, если задача некорректна, иначе True
        """
        if not result_simplex_cycle:
            report = "Функция неограничена"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return []

        if not result_simplex_cycle[0]:
            print("Обычный ход")
            return []

        print("Получение ответа")

        basis = result_simplex_cycle[1]
        simplex_table = result_simplex_cycle[2]

        point = SimplexMethodSolver.get_point_answer(simplex_table, basis)
        value_function = SimplexMethodSolver.get_function_answer(simplex_table, method)

        if is_need_to_report:
            self.answer_on_simplex_method_received.emit(point, value_function)

        SimplexMethodSolver.print_answer(point, value_function)
        return True

    def check_answer_to_artificial_basis_method(self, result_simplex_cycle, simplex_table, is_need_to_report=True):
        """
        Реализует проверку ответа при завершении итераций на метода искусственого базиса
        :param result_simplex_cycle: результат (базис, вспомогательная симплекс-таблица)
        :param simplex_table исходная симплекс-таблица
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        :return: пустой список, если задача некорректна, иначе True
        """
        if not result_simplex_cycle:
            report = "Функция неограничена"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return []

        if not result_simplex_cycle[0]:
            print("Обычный ход")
            return []

        print("Получение ответа")

        print("результат симплекс цикла", result_simplex_cycle)

        basis = result_simplex_cycle[1]
        supporting_simplex_table = result_simplex_cycle[2]

        # Проверка: после основного цикла симплекс метода в базисе не осталось искуственных переменных
        for i in range(0, len(basis)):
            if i >= len(basis):
                continue

            if basis[i] >= len(simplex_table[0]) - 1:
                report = f"Базис содержит искуственную переменную: {basis[i] + 1}"

                if is_need_to_report:
                    self.report_received.emit(report)

                print(report)

                # Для i строки ищем ненулевой коэффициент в строке, он войдет в базис вместо искуственной переменной
                variable_artificial_is_replaces = False

                for j in range(0, len(simplex_table[0]) - 1):
                    if supporting_simplex_table[i][j] != 0:
                        tmp_basis = copy.deepcopy(basis)
                        tmp_basis[i] = j

                        tmp_table = copy.deepcopy(supporting_simplex_table)
                        tmp_table = self.go_to_base(tmp_basis, tmp_table)
                        if tmp_table == []:
                            report = f"Не удалось перейти к новому базису: {tmp_basis}"

                            if is_need_to_report:
                                self.report_received.emit(report)

                            print(report)
                            continue

                        real_tmp_basis = self.get_basis_simplex_table_in_the_right_order(tmp_table, tmp_basis)

                        supporting_simplex_table = tmp_table

                        if is_need_to_report:
                            self.simplex_table_to_a_new_step_received.emit(supporting_simplex_table, real_tmp_basis)

                        result_simplex_cycle = self.run_the_simplex_method_cycle(real_tmp_basis,
                                                                                 supporting_simplex_table,
                                                                                 is_need_to_report=is_need_to_report)

                        if result_simplex_cycle != []:
                            basis = result_simplex_cycle[1]
                            supporting_simplex_table = result_simplex_cycle[2]
                            variable_artificial_is_replaces = True
                            break

                # Поверяем, что не осталось
                if not variable_artificial_is_replaces:
                    report = "Функция неограничена"

                    if is_need_to_report:
                        self.report_received.emit(report)

                    print(report)
                    return []

        print(supporting_simplex_table)
        print(supporting_simplex_table[-1][-1])

        # Проверяем значение функции, получившееся в результате метода искуственного базиса
        if supporting_simplex_table[-1][-1] < 0:
            # Значение функции отрицательно => функция неограничена
            report = "Функция неограничена"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return []
        elif supporting_simplex_table[-1][-1] > 0:
            # Значение функции положительно => исходная система несовместна
            report = "Система несовместна"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return []

        # Получаем точку, соответствующую найденному базису
        point = [Fraction(0, 1) for _ in range(len(simplex_table[0]) - 1)]
        for i in range(len(supporting_simplex_table) - 1):
            point[basis[i]] = supporting_simplex_table[i][-1]

        if is_need_to_report:
            self.basis_found_in_artificial_method.emit(point)

        return basis

    def solve_artificial_basis_method(self, function, limits, method, is_need_to_report=True):
        """
        Реализует решение задачи минимизации/максимизации целевой функции методом искуственного базиса
        :param function: функция
        :param limits: массив ограничений
        :param method: задача (минимизировать, максимизировать)
        :param is_need_to_report True, если требуется отчет об успешности операции, иначе False
        """

        function_original = copy.deepcopy(function)
        limits_original = copy.deepcopy(limits)

        # Задача максимизации -> приводим её к зададаче минимизации
        if method == Method.MAXIMIZE:
            for i in range(0, len(function)):
                function[i] *= -1

        # Удаляем нулевые строки из матрицы, если такие есть
        limits = Helper.delete_zero_rows_from_matrix(limits)

        # Расчитываем ранг матрицы ограничений
        rank_matrix, pos_zero_row = Helper.get_rang_matrix(limits)
        print("Ранг матрицы", rank_matrix)
        print("Позиции нулевых ограничений", pos_zero_row)

        # Нет ограничений => нечего решать
        if not limits:
            report = "В результате решения задачи не осталось уникальных ограничений. Нет решения"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return []

        # Ранг матрицы ограничений > количество переменных => задача некорректна
        if rank_matrix > len(limits[0]) - 1:
            report = "Ранг матрицы ограничений больше, чем количество переменных. Исходная задача некорректна"

            if is_need_to_report:
                self.report_received.emit(report)

            print(report)
            return []

        # Формируем таблицу для исходной задачи
        simplex_table = SimplexMethodSolver.create_simplex_table(function, limits, pos_zero_row)
        print("Исходная задача")
        SimplexMethodSolver.print_simplex_table(simplex_table)

        # Формируем таблицу для вспомогательной задачи
        count_variables = len(function) + rank_matrix - 1
        basis = [i for i in range(len(function) - 1, count_variables)]
        supporting_simplex_table = SimplexMethodSolver.create_supporting_simplex_table(limits, pos_zero_row, basis,
                                                                                       count_variables)
        print("Вспомогательная задача")
        SimplexMethodSolver.print_simplex_table(supporting_simplex_table)

        if is_need_to_report:
            self.support_simplex_table_received.emit(supporting_simplex_table, basis)

        # Решение методом искуственного базиса
        result_simplex_cycle = self.run_the_simplex_method_cycle(basis, supporting_simplex_table,
                                                                 is_need_to_report=is_need_to_report)

        # Формирование ответа (получен искуственный базис)
        optimal_basis = self.check_answer_to_artificial_basis_method(result_simplex_cycle, simplex_table,
                                                                     is_need_to_report=is_need_to_report)

        print("ПОЛУЧЕН ОПТИМАЛЬНЫЙ БАЗИС", optimal_basis)

        if optimal_basis == []:
            return []

        # Решение классической симплекс задачи с полученным базисом
        return self.solve_base_simplex_method(function_original, limits_original, optimal_basis, method,
                                              is_need_to_report=is_need_to_report)
