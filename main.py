import sys
from PyQt5.QtWidgets import QApplication
from model import TripleNumberModel
from view import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Создаем модель
    model = TripleNumberModel()
    
    # Создаем главное окно
    window = MainWindow(model)
    
    # Подписываем окно на изменения модели
    model.add_observer(window)
    
    # Первоначальное обновление интерфейса
    window.model_changed()
    
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
