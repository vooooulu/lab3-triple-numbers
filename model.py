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
        self.load_from_file()
    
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
            self.save_to_file()
            self._notify_observers()
    
    def set_b(self, value):
        """Ограничивающее поведение для B"""
        value = max(0, min(100, value))
        # Корректируем значение чтобы было в [A, C]
        corrected = max(self._a, min(value, self._c))
        
        if corrected != self._b:
            self._b = corrected
            self.save_to_file()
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
            self.save_to_file()
            self._notify_observers()
    
    def _notify_observers(self):
        for observer in self._observers:
            observer.model_changed()
    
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
            pass
    
    def load_from_file(self):
        """Загрузить значения из файла"""
        try:
            if self._config_file.exists():
                with open(self._config_file, 'r') as f:
                    data = json.load(f)
                
                # Загружаем значения
                self._a = max(0, min(100, data.get('a', 0)))
                self._b = max(0, min(100, data.get('b', 50)))
                self._c = max(0, min(100, data.get('c', 100)))
                
                # Гарантируем выполнение ограничений
                if self._a > self._b:
                    self._b = self._a
                if self._b > self._c:
                    self._c = self._b
                
        except Exception:
            pass  # Используем значения по умолчанию
