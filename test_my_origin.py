from goto_my_origin import with_goto

@with_goto
def calculator():
    print("=== КАЛЬКУЛЯТОР ===")

    states = {
        'start': 1,
        'get_input': 2,
        'calculate': 3,
        'show_result': 4,
        'ask_continue': 5,
        'end': 6
    }
    
    current_state = states['start']
    
    while current_state != states['end']:
        if current_state == states['start']:
            print("\n1. Сложение")
            print("2. Вычитание")
            print("3. Умножение")
            print("4. Деление")
            print("5. Выход")
            current_state = states['get_input']
            
        elif current_state == states['get_input']:
            try:
                choice = input("\nВыберите операцию (1-5): ")
                
                if choice == '5':
                    current_state = states['end']
                    continue
                    
                if choice not in ['1', '2', '3', '4']:
                    print("Ошибка! Введите число от 1 до 5")
                    current_state = states['get_input']
                    continue

                num1 = float(input("Введите первое число: "))
                num2 = float(input("Введите второе число: "))

                current_state = states['calculate']
                operation = choice
                
            except ValueError:
                print("Ошибка! Введите корректное число")
                current_state = states['get_input']
                
        elif current_state == states['calculate']:
            result = None
            if operation == '1':
                result = num1 + num2
            elif operation == '2':
                result = num1 - num2
            elif operation == '3':
                result = num1 * num2
            elif operation == '4':
                if num2 != 0:
                    result = num1 / num2
                else:
                    print("Ошибка: деление на ноль!")
                    current_state = states['get_input']
                    continue
            
            if result is not None:
                current_state = states['show_result']
                calc_result = result
                
        elif current_state == states['show_result']:
            print(f"\nРезультат: {calc_result}")
            current_state = states['ask_continue']
            
        elif current_state == states['ask_continue']:
            answer = input("\nПродолжить? (да/нет): ").lower()
            if answer in ['да', 'д', 'yes', 'y']:
                current_state = states['start']
            else:
                current_state = states['end']
    
    print("\nСпасибо за использование калькулятора!")

if __name__ == "__main__":
    calculator()
