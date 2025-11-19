from PySide6.QtWidgets import QApplication

from main_window import MainWindow

if __name__ == "__main__":

    application = QApplication()
    main_window = MainWindow()
    with open("style.qss", "r") as file:
        main_window.setStyleSheet(file.read())

    main_window.showFullScreen()
    application.exec()
