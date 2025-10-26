from PySide6.QtWidgets import QApplication

from main_window import MainWindow
from simplex_method_backend import SimplexMethodSolver, Helper

if __name__ == "__main__":
    result_read = Helper.read_task_from_file("tests/test_5.txt")
    result_find_basis = SimplexMethodSolver.solve_artificial_basis_method(result_read[0], result_read[1],
                                                                          result_read[2])

    if not result_find_basis:
        print("Не получилось подобрать опорный план для задачи")
    else:
        basis = result_find_basis[0]
        simplex_table = result_find_basis[1]
        SimplexMethodSolver.solve_base_simplex_method(simplex_table, basis, result_read[2])

    application  = QApplication()
    main_window = MainWindow()
    main_window.show()
    application.exec()