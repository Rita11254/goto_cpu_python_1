import ast
import inspect

class GotoTransformer(ast.NodeTransformer):
    def __init__(self):
        self.labels = {}
        self.gotos = []
        self.label_counter = 0
    
    def visit_Expr(self, node):
        if isinstance(node.value, ast.Attribute):
            if isinstance(node.value.value, ast.Name):
                if node.value.value.id == 'label':
                    label_name = node.value.attr
                    self.labels[label_name] = self.label_counter
                    self.label_counter += 1
                    return ast.Pass()
                elif node.value.value.id == 'goto':
                    label_name = node.value.attr
                    self.gotos.append((label_name, node))
                    return ast.Continue()
        return self.generic_visit(node)
    
    def transform_function(self, func_ast):
        self.visit(func_ast)
        
        if self.gotos:
            return self._rebuild_with_goto(func_ast)
        
        return func_ast
    
    def _rebuild_with_goto(self, func_ast):
        func_ast.body.insert(0, ast.Assign(
            targets=[ast.Name(id='__goto_label', ctx=ast.Store())],
            value=ast.Constant(value=None)
        ))

        while_loop = ast.While(
            test=ast.Constant(value=True),
            body=func_ast.body,
            orelse=[]
        )
        
        func_ast.body = [while_loop]
        
        return func_ast

def with_goto_ast(func):
    source = inspect.getsource(func)
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == func.__name__:
            transformer = GotoTransformer()
            transformed = transformer.transform_function(node)

            code_obj = compile(ast.Module(body=[transformed], type_ignores=[]),
                             filename=func.__code__.co_filename,
                             mode='exec')

            namespace = func.__globals__.copy()
            exec(code_obj, namespace)
            new_func = namespace[func.__name__]
            functools.update_wrapper(new_func, func)
            return new_func
    
    return func

def with_goto_simple(func):
    def wrapper(*args, **kwargs):
        label = None
        
        while True:
            if label is None:
                result = func(*args, **kwargs, __goto_label=None)
                return result
            else:
                result = func(*args, **kwargs, __goto_label=label)
                return result
    
    return wrapper

try:
    HAS_GOTO_LIB = True
except ImportError:
    HAS_GOTO_LIB = False
    def with_goto(func):
        return func
    
if __name__ == "__main__":
    def factorial_emulated(n):
        result = 1
        current_label = 'start'
        
        while True:
            if current_label == 'start':
                current_label = 'loop'
            
            elif current_label == 'loop':
                if n <= 1:
                    current_label = 'end'
                else:
                    result *= n
                    n -= 1
                    current_label = 'loop'
            
            elif current_label == 'end':
                return result
            
            else:
                break
    
    print("Факториал 5 (симуляция):", factorial_emulated(5))

    def sum_numbers(n):
        total = 0
        i = 1
        current_label = 'start'
        
        while True:
            if current_label == 'start':
                current_label = 'loop'
            
            elif current_label == 'loop':
                if i > n:
                    current_label = 'end'
                else:
                    total += i
                    i += 1
                    current_label = 'loop'
            
            elif current_label == 'end':
                return total
    
    print("Сумма 1..10:", sum_numbers(10))
