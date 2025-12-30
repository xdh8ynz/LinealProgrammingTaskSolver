from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from backend.supporting_functions import Helper
from main_window import MainWindow

# TODO: добавить название файла, конвертировать в .exe

# TODO: добавить еще какой-нибудь способ для заливки графиков

# TODO: протестировать все (особенно пошаговый)

# TODO: протестировать графический способ весь (все тесты)п

if __name__ == "__main__":
    application = QApplication()
    main_window = MainWindow()
    main_window.setWindowTitle("Laboratory_MO")
    main_window.setWindowIcon(QIcon("resources/icon_app.png"))

    with open(Helper.get_absolute_path("resources/style.qss"), "r") as file:
        main_window.setStyleSheet(file.read())
    main_window.signal_to_close_app.connect(QApplication.closeAllWindows)
    main_window.showFullScreen()
    application.exec()
