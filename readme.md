Лабораторная работа №3.2 - Приложение с GUI для управления тремя числами с ограничениями.
- Три числа A, B, C в диапазоне 0-100
- Ограничение: A ≤ B ≤ C
- Три типа контролов для каждого числа
- Сохранение состояния между запусками
- Реализация паттерна MVC
```bash
pip install PyQt5
python main.py

```bash
# Восстанавливаем model.py
cat > model.py << 'EOF'
import json
from pathlib import Path

class TripleNumberModel:
    """Модель для хранения трех чисел с ограничениями A <= B <= C"""
    
    def __init__(self):
        self._a = 0
        self._b = 50
        self._c = 100
        self._observers = []
    
    def add_observer(self, observer):
        self._observers.append(observer)
    
    def get_values(self):
        return self._a, self._b, self._c
