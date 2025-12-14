# просто имитируем как будто goto есть

def with_goto(func):
    def wrapper(*args, **kwargs):
        labels = {}

        def goto(label_name):
            nonlocal current_label
            current_label = label_name

        current_label = None
        result = None

        states = {
            'start': lambda: print("Начало") or 'loop',
            'loop': lambda: (
                print("В цикле"),
                input("Продолжить? ") == 'да' and 'loop' or 'end'
            )[1],
            'end': lambda: print("Конец") or None
        }
        state = 'start'
        while state:
            state = states[state]()
        return result
    return wrapper

if __name__ == "__main__":
    @with_goto
    def example():
        print("Привет")
        goto .end
        print("Конец")
    
    example()
