from goto_simple_working import with_goto

@with_goto
def simple_test():
    label .start
    print("Повторение")
    answer = input("Еще раз? (да/нет): ").lower()
    if answer == 'да': goto .start
    print("Завершено!")

@with_goto
def calculator():
    label .menu
    print("\n=== КАЛЬКУЛЯТОР ===")
    print("1. Сложить")
    print("2. Вычесть")
    print("3. Выйти")
    choice = input("Выберите: ")
    if choice == '1': goto .add
    if choice == '2': goto .subtract
    if choice == '3': goto .exit
    print("Неверный выбор!"); goto .menu  
    
    label .add
    c = 1
    print("Введите два числа: ")
    a, b = map(float, input().split())
    print(f"Результат: {a + b}")
    goto .menu
    
    label .subtract
    c = 1
    print("Введите два числа: ")
    a, b = map(float, input().split())
    print(f"Результат: {a - b}")
    goto .menu
    
    label .exit
    print("Выход из калькулятора")

if __name__ == "__main__":
    print("=== Тест 1: Простой цикл ===")
    simple_test()
    
    print("\n=== Тест 2: Калькулятор ===")
    calculator()
