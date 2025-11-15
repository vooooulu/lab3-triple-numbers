import json
from pathlib import Path

class TripleNumberModel:
    """Модель для хранения трех чисел с ограничениями A <= B <= C"""
    
    def __init__(self):
        self._a = 0
        self._b = 50
        self._c = 100
        self._observers = []
        self._config_file = Path.home() / "triple_numbers_config.json"
    
    def add_observer(self, observer):
        self._observers.append(observer)
    
    def get_values(self):
        return self._a, self._b, self._c
    
    def set_a(self, value):
        """Разрешающее поведение для A"""
        value = max(0, min(100, value))
        old_a, old_b, old_c = self._a, self._b, self._c
        
        self._a = value
        # Корректируем B и C если нужно
        if self._a > self._b:
            self._b = self._a
        if self._a > self._c:
            self._c = self._a
        
        if (old_a, old_b, old_c) != (self._a, self._b, self._c):
            self._notify_observers()
    
    def set_b(self, value):
        """Ограничивающее поведение для B"""
        value = max(0, min(100, value))
        # Корректируем значение чтобы было в [A, C]
        corrected = max(self._a, min(value, self._c))
        
        if corrected != self._b:
            self._b = corrected
            self._notify_observers()
    
    def set_c(self, value):
        """Разрешающее поведение для C"""
        value = max(0, min(100, value))
        old_a, old_b, old_c = self._a, self._b, self._c
        
        self._c = value
        # Корректируем A и B если нужно
        if self._c < self._b:
            self._b = self._c
        if self._c < self._a:
            self._a = self._c
        
        if (old_a, old_b, old_c) != (self._a, self._b, self._c):
            self._notify_observers()
    
    def _notify_observers(self):
        for observer in self._observers:
            observer.model_changed()
