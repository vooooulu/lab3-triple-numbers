import sys
import json
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QSpinBox, QSlider)
from PyQt5.QtCore import Qt
from PyQt5 import QtGui

class TripleNumberModel:
    """
    Модель для хранения трех чисел A, B, C с ограничениями:
    - A <= B <= C
    - Все числа в диапазоне 0-100
    """
    
    def __init__(self):
        self._a = 0
        self._b = 50
        self._c = 100
        self._observers = []
        self._config_file = Path.home() / "triple_numbers_config.json"
        self._notify_enabled = True
        self.load_from_file()
    
    def add_observer(self, observer):
        """Добавить наблюдателя для уведомлений об изменениях"""
        self._observers.append(observer)
    
    def remove_observer(self, observer):
        """Удалить наблюдателя"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify_observers(self):
        """Уведомить всех наблюдателей об изменении"""
        if self._notify_enabled:
            for observer in self._observers:
                observer.model_changed()
    
    def get_values(self):
        """Получить текущие значения"""
        return self._a, self._b, self._c
    
    def set_a(self, value):
        """Установить значение A (разрешающее поведение)"""
        value = self._clamp_value(value)
        old_a, old_b, old_c = self._a, self._b, self._c
        
        # Сохраняем желаемое значение A пользователя
        desired_a = value
        
        # Разрешающее поведение: корректируем A, B, C чтобы удовлетворить ограничениям
        self._a = desired_a
        
        # Гарантируем A <= B
        if self._a > self._b:
            self._b = self._a
        
        # Гарантируем A <= C (если A стало больше C, увеличиваем C)
        if self._a > self._c:
            self._c = self._a
        
        # Уведомляем только если значения изменились
        if (old_a, old_b, old_c) != (self._a, self._b, self._c):
            self.save_to_file()
            self.notify_observers()
    
    def set_b(self, value):
        """Установить значение B (ограничивающее поведение)"""
        value = self._clamp_value(value)
        old_b = self._b
        
        # Ограничивающее поведение: корректируем значение чтобы оно было в [A, C]
        corrected_b = max(self._a, min(value, self._c))
        
        if corrected_b != self._b:
            self._b = corrected_b
            self.save_to_file()
            self.notify_observers()
    
    def set_c(self, value):
        """Установить значение C (разрешающее поведение)"""
        value = self._clamp_value(value)
        old_a, old_b, old_c = self._a, self._b, self._c
        
        # Сохраняем желаемое значение C пользователя
        desired_c = value
        
        # Разрешающее поведение: корректируем A, B, C чтобы удовлетворить ограничениям
        self._c = desired_c
        
        # Гарантируем B <= C
        if self._c < self._b:
            self._b = self._c
        
        # Гарантируем A <= C (если C стало меньше A, уменьшаем A)
        if self._c < self._a:
            self._a = self._c
        
        # Уведомляем только если значения изменились
        if (old_a, old_b, old_c) != (self._a, self._b, self._c):
            self.save_to_file()
            self.notify_observers()
    
    def _clamp_value(self, value):
        """Ограничить значение диапазоном 0-100"""
        return max(0, min(100, value))
    
    def _ensure_constraints(self):
        """Гарантировать выполнение ограничений A <= B <= C"""
        # Сначала гарантируем A <= C
        if self._a > self._c:
            self._a, self._c = self._c, self._a
        
        # Затем гарантируем что B в [A, C]
        self._b = max(self._a, min(self._b, self._c))
    
    def save_to_file(self):
        """Сохранить значения в файл"""
        try:
            data = {
                'a': self._a,
                'b': self._b, 
                'c': self._c
            }
            with open(self._config_file, 'w') as f:
                json.dump(data, f)
        except Exception:
            pass  # Игнорируем ошибки сохранения
    
    def load_from_file(self):
        """Загрузить значения из файла"""
        try:
            if self._config_file.exists():
                with open(self._config_file, 'r') as f:
                    data = json.load(f)
                    
                    # Временно отключаем уведомления во время загрузки
                    self._notify_enabled = False
                    
                    self._a = self._clamp_value(data.get('a', 0))
                    self._b = self._clamp_value(data.get('b', 50))
                    self._c = self._clamp_value(data.get('c', 100))
                    
                    # Гарантируем выполнение ограничений
                    self._ensure_constraints()
                    
                    self._notify_enabled = True
        except Exception:
            pass  # Игнорируем ошибки загрузки

class NumberControl(QWidget):
    """Виджет для управления одним числом через три компонента"""
    
    def __init__(self, label, model_getter, model_setter):
        super().__init__()
        self.model_getter = model_getter
        self.model_setter = model_setter
        self._updating = False
        self.init_ui(label)
    
    def init_ui(self, label):
        layout = QVBoxLayout()
        
        # Метка
        layout.addWidget(QLabel(label))
        
        # TextBox (QLineEdit)
        self.text_edit = QLineEdit()
        self.text_edit.setValidator(QtGui.QIntValidator(0, 100))
        self.text_edit.editingFinished.connect(self.on_text_changed)
        layout.addWidget(self.text_edit)
        
        # NumericUpDown (QSpinBox)
        self.spin_box = QSpinBox()
        self.spin_box.setRange(0, 100)
        self.spin_box.valueChanged.connect(self.on_spin_changed)
        layout.addWidget(self.spin_box)
        
        # TrackBar (QSlider)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.valueChanged.connect(self.on_slider_changed)
        layout.addWidget(self.slider)
        
        self.setLayout(layout)
    
    def update_display(self, value):
        """Обновить отображение всех компонентов"""
        self._updating = True
        
        self.text_edit.setText(str(value))
        self.spin_box.setValue(value)
        self.slider.setValue(value)
        
        self._updating = False
    
    def on_text_changed(self):
        """Обработчик изменения текстового поля"""
        if self._updating:
            return
        
        text = self.text_edit.text()
        if text and text.isdigit():
            value = int(text)
            if 0 <= value <= 100:
                self.model_setter(value)
            else:
                # Восстанавливаем предыдущее значение если вне диапазона
                self.update_display(self.model_getter())
        else:
            # Если ввод некорректный, восстанавливаем предыдущее значение
            self.update_display(self.model_getter())
    
    def on_spin_changed(self, value):
        """Обработчик изменения спинбокса"""
        if self._updating:
            return
        self.model_setter(value)
    
    def on_slider_changed(self, value):
        """Обработчик изменения слайдера"""
        if self._updating:
            return
        self.model_setter(value)

class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.model = TripleNumberModel()
        self.update_count = 0
        self.init_ui()
        
        # Подписываемся на изменения модели
        self.model.add_observer(self)
        
        # Первоначальное обновление (только одно!)
        self.model_changed()
    
    def init_ui(self):
        self.setWindowTitle('Triple Numbers MVC - Lab 3.2')
        self.setGeometry(100, 100, 400, 500)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # Создаем контролы для каждого числа
        self.control_a = NumberControl("A (разрешающее):", 
                                     lambda: self.model.get_values()[0],
                                     self.model.set_a)
        
        self.control_b = NumberControl("B (ограничивающее):", 
                                     lambda: self.model.get_values()[1],
                                     self.model.set_b)
        
        self.control_c = NumberControl("C (разрешающее):", 
                                     lambda: self.model.get_values()[2],
                                     self.model.set_c)
        
        layout.addWidget(self.control_a)
        layout.addWidget(self.control_b)
        layout.addWidget(self.control_c)
        
        # Метка для отладки количества обновлений
        self.debug_label = QLabel("Обновлений: 0")
        layout.addWidget(self.debug_label)
        
        # Текущие значения
        self.values_label = QLabel("A = 0, B = 0, C = 0")
        layout.addWidget(self.values_label)
        
        # Информационная метка
        info_label = QLabel("Правила:\n• A ≤ B ≤ C\n• Все значения 0-100\n• A и C - разрешающее поведение\n• B - ограничивающее поведение")
        info_label.setStyleSheet("QLabel { color: gray; font-size: 10px; background-color: #f0f0f0; padding: 5px; }")
        layout.addWidget(info_label)
        
        central_widget.setLayout(layout)
    
    def model_changed(self):
        """Обработчик изменения модели"""
        self.update_count += 1
        self.debug_label.setText(f"Обновлений: {self.update_count}")
        
        a, b, c = self.model.get_values()
        self.values_label.setText(f"A = {a}, B = {b}, C = {c}")
        
        # Обновляем все контролы
        self.control_a.update_display(a)
        self.control_b.update_display(b)
        self.control_c.update_display(c)

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()