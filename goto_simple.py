import inspect
import re

def with_goto(func):
    def wrapper(*args, **kwargs):
        source = inspect.getsource(func)
        lines = source.split('\n')

        for i, line in enumerate(lines):
            if line.strip().startswith('def '):
                func_start = i
                break
        else:
            func_start = 0

        code_lines = lines[func_start + 1:]

        clean_lines = []
        indent = None
        for line in code_lines:
            stripped = line.lstrip()
            if stripped:
                if indent is None:
                    indent = len(line) - len(stripped)
                clean_lines.append(line[indent:] if len(line) >= indent else stripped)
            else:
                clean_lines.append('')

        clean_lines = [line for line in clean_lines if line.strip()]

        labels = {}
        executable_lines = []
        for i, line in enumerate(clean_lines):
            stripped = line.strip()
            if stripped.startswith('label .'):
                match = re.match(r'label \.(\w+)', stripped)
                if match:
                    label_name = match.group(1)
                    labels[label_name] = len(executable_lines) 
            else:
                executable_lines.append(line)

        namespace = func.__globals__.copy()

        arg_names = func.__code__.co_varnames[:func.__code__.co_argcount]
        local_vars = dict(zip(arg_names, args))
        local_vars.update(kwargs)
        namespace.update(local_vars)

        pc = [0]
        
        def goto(label_name):
            if label_name in labels:
                pc[0] = labels[label_name]
            else:
                raise NameError(f"Label '{label_name}' not found")
        
        namespace['goto'] = goto

        while pc[0] < len(executable_lines):
            line = executable_lines[pc[0]]

            if 'goto .' in line:
                match = re.search(r'goto \.(\w+)', line)
                if match:
                    label_name = match.group(1)
                    new_line = re.sub(r'goto \.(\w+)', r'goto("\1")', line)
                    exec(new_line, namespace, namespace)
                else:
                    exec(line, namespace, namespace)
            else:
                exec(line, namespace, namespace)
            
            pc[0] += 1
    
    return wrapper
