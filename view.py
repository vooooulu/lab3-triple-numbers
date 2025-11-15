from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, 
                             QSpinBox, QSlider, QApplication)
from PyQt5.QtCore import Qt
from PyQt5 import QtGui
import sys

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
        if self._updating:
            return
        text = self.text_edit.text()
        if text and text.isdigit():
            value = int(text)
            self.model_setter(value)
        else:
            self.update_display(self.model_getter())
    
    def on_spin_changed(self, value):
        if self._updating:
            return
        self.model_setter(value)
    
    def on_slider_changed(self, value):
        if self._updating:
            return
        self.model_setter(value)

class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self, model):
        super().__init__()
        self.model = model
        self.update_count = 0
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Triple Numbers MVC')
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
        
        # Метка для отладки
        self.debug_label = QLabel("Обновлений: 0")
        layout.addWidget(self.debug_label)
        
        # Текущие значения
        self.values_label = QLabel("A = 0, B = 0, C = 0")
        layout.addWidget(self.values_label)
        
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
