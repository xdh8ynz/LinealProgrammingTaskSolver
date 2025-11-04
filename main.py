from PySide6.QtWidgets import QApplication

from main_window import MainWindow

if __name__ == "__main__":

    application = QApplication()
    main_window = MainWindow()

    main_window.show()
    application.exec()
