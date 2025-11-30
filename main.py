from PySide6.QtWidgets import QApplication

from main_window import MainWindow

# TODO: добавить название файла, конвертировать в .exe
if __name__ == "__main__":
    application = QApplication()
    main_window = MainWindow()
    with open("style.qss", "r") as file:
        main_window.setStyleSheet(file.read())
    main_window.signal_to_close_app.connect(QApplication.closeAllWindows)
    main_window.showFullScreen()
    application.exec()
