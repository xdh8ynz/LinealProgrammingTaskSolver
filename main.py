from PySide6.QtWidgets import QApplication

from main_window import MainWindow

# TODO: добавить название файла, конвертировать в .exe

# TODO: протестировать. Добавить тесты для графического способа. Добавить комментарии

#TODO: изменить страницу о приложении (добавить информацию о граф. методе, добавить то,
# что иденексы в файле с 1, и если - - подряд то должен быт ьсначала + затем - (-14x1 + -15x2о)

if __name__ == "__main__":
    application = QApplication()
    main_window = MainWindow()
    with open("style.qss", "r") as file:
        main_window.setStyleSheet(file.read())
    main_window.signal_to_close_app.connect(QApplication.closeAllWindows)
    main_window.showFullScreen()
    application.exec()
