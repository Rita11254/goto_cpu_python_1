import random
from enum import Enum
from typing import List, Tuple
import sys
import os

class PredictorState(Enum):
    STRONGLY_NOT_TAKEN = 0  # 00
    WEAKLY_NOT_TAKEN = 1    # 01
    WEAKLY_TAKEN = 2        # 10
    STRONGLY_TAKEN = 3      # 11

class TwoBitBranchPredictor:
    def __init__(self):
        self.state = PredictorState.STRONGLY_NOT_TAKEN
    
    @property
    def state_str(self) -> str:
        names = {
            PredictorState.STRONGLY_NOT_TAKEN: "SNT (00)",
            PredictorState.WEAKLY_NOT_TAKEN: "WNT (01)",
            PredictorState.WEAKLY_TAKEN: "WT  (10)",
            PredictorState.STRONGLY_TAKEN: "ST  (11)"
        }
        return names[self.state]
    
    def predict(self) -> bool:
        return self.state.value >= 2
    
    def update(self, actual: bool):
        if actual:
            if self.state == PredictorState.STRONGLY_NOT_TAKEN:
                self.state = PredictorState.WEAKLY_NOT_TAKEN
            elif self.state == PredictorState.WEAKLY_NOT_TAKEN:
                self.state = PredictorState.WEAKLY_TAKEN
            elif self.state == PredictorState.WEAKLY_TAKEN:
                self.state = PredictorState.STRONGLY_TAKEN
        else:
            if self.state == PredictorState.STRONGLY_TAKEN:
                self.state = PredictorState.WEAKLY_TAKEN
            elif self.state == PredictorState.WEAKLY_TAKEN:
                self.state = PredictorState.WEAKLY_NOT_TAKEN
            elif self.state == PredictorState.WEAKLY_NOT_TAKEN:
                self.state = PredictorState.STRONGLY_NOT_TAKEN

def generate_pattern(pattern_type: int, size: int) -> List[bool]:
    pattern = []
    
    if pattern_type == 1:  # Всегда TAKEN
        pattern = [True] * size
        
    elif pattern_type == 2:  # Всегда NOT TAKEN
        pattern = [False] * size
        
    elif pattern_type == 3:  # Чередование T/N
        pattern = [i % 2 == 0 for i in range(size)]
        
    elif pattern_type == 4:  # Паттерн T,T,N,N,T,T,N,N...
        pattern = [(i // 2) % 2 == 0 for i in range(size)]
        
    elif pattern_type == 5:  # Сложный паттерн (T,T,T,N,N,T,N,N)
        base_pattern = [True, True, True, False, False, True, False, False]
        pattern = [base_pattern[i % len(base_pattern)] for i in range(size)]
        
    elif pattern_type == 6:  # Случайный
        pattern = [random.choice([True, False]) for _ in range(size)]
    
    return pattern

def print_colored(text: str, color_code: str):
    if sys.platform != "win32" or "TERM" in os.environ:
        print(f"{color_code}{text}\033[0m", end="")
    else:
        print(text, end="")

def print_header():
    print("\n" + "="*80)
    print(f"{'Шаг':<6} {'Состояние':<15} {'Предсказание':<15} {'Реальность':<15} {'Результат':<15}")
    print("-"*80)

def simulate_predictor(pattern_type: int, steps: int):
    pattern = generate_pattern(pattern_type, steps)
    predictor = TwoBitBranchPredictor()

    correct = 0
    history = []
    
    print_header()
    
    for step in range(steps):
        actual = pattern[step]
        prediction = predictor.predict()
        is_correct = (prediction == actual)
        if is_correct:
            correct += 1
        history.append((step, predictor.state_str, prediction, actual, is_correct))

        print(f"{step+1:<6}", end=" ")
        print(f"{predictor.state_str:<15}", end=" ")
        print(f"{'TAKEN' if prediction else 'NOT TAKEN':<15}", end=" ")
        print(f"{'TAKEN' if actual else 'NOT TAKEN':<15}", end=" ")

        if is_correct:
            print_colored("✓ ВЕРНО", "\033[32m")
        else:
            print_colored("✗ ОШИБКА", "\033[31m")
        print()

        predictor.update(actual)
    
    print("="*80)
    print("\nСТАТИСТИКА:")
    print(f"   Всего переходов: {steps}")
    print(f"   Верных предсказаний: {correct}")
    print(f"   Ошибочных предсказаний: {steps - correct}")
    accuracy = (correct / steps) * 100
    print(f"   Точность: {accuracy:.2f}%")

    if steps - correct > 0:
        error_indices = [i+1 for i, (_, _, _, _, correct) in enumerate(history) if not correct]
        print(f"   Ошибки на шагах: {error_indices}")

    print(f"\nРЕАЛЬНЫЙ ПАТТЕРН ПЕРЕХОДОВ:")
    pattern_str = " ".join(["T" if p else "N" for p in pattern])
    print(f"   {pattern_str}")
    print(f"\nПРЕДСКАЗАННЫЙ ПАТТЕРН:")
    predicted_str = " ".join(["T" if h[2] else "N" for h in history])
    print(f"   {predicted_str}")

    print(f"\nСРАВНЕНИЕ (R=Реальность, P=Предсказание):")
    for i in range(0, steps, 20):  # По 20 шагов в строке
        chunk = pattern[i:min(i+20, steps)]
        pred_chunk = [h[2] for h in history[i:min(i+20, steps)]]
        
        reality_line = "R: " + " ".join(["T" if p else "N" for p in chunk])
        predict_line = "P: " + " ".join(["T" if p else "N" for p in pred_chunk])
        diff_line = "   "
        for j in range(len(chunk)):
            if chunk[j] == pred_chunk[j]:
                diff_line += "  "
            else:
                diff_line += "↑ "
        
        print(reality_line)
        print(predict_line)
        print(diff_line)
        print()

def show_demo():
    """Показывает демонстрацию разных паттернов"""
    print("РАБОТЫ BRANCH PREDICTOR")
    print("\nПаттерны для демонстрации:")
    
    demo_patterns = [
        ("1. Всегда TAKEN", 1),
        ("2. Всегда NOT TAKEN", 2),
        ("3. Чередование T/N (худший случай для 2-битного)", 3),
        ("4. Паттерн T,T,N,N,T,T,N,N...", 4),
        ("5. Сложный паттерн T,T,T,N,N,T,N,N...", 5),
        ("6. Случайный паттерн", 6)
    ]
    
    for i, (desc, pattern_type) in enumerate(demo_patterns):
        print(f"\n{'='*60}")
        print(f"ДЕМО #{i+1}: {desc}")
        print(f"{'='*60}")
        
        # Для каждого паттерна разное количество шагов
        steps = 12 if pattern_type in [3, 4, 5] else 8
        
        simulate_predictor(pattern_type, steps)
        
        if i < len(demo_patterns) - 1:
            input("\nНажмите Enter для следующей демонстрации...")

def main():
    print("BRANCH PREDICTOR НА PYTHON")
    print("="*60)
    
    while True:
        print("\nВыберите режим:")
        print("1. Демонстрация всех паттернов")
        print("2. Выход")
        
        try:
            mode = int(input("Ваш выбор (1-2): "))
            
            if mode == 1:
                show_demo()
            elif mode == 2:
                print("До свидания!")
                break
            else:
                print("Неверный выбор. Попробуйте снова.")
                
        except ValueError:
            print("Пожалуйста, введите число от 1 до 2.")

if __name__ == "__main__":
    main()
