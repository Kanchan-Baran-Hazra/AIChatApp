import ast
import operator as op
import math

# Supported safe operators
ALLOWED_OPERATORS = {
    ast.Add: op.add, 
    ast.Sub: op.sub, 
    ast.Mult: op.mul,
    ast.Div: op.truediv, 
    ast.Pow: op.pow, 
    ast.BitXor: op.xor,
    ast.USub: op.neg, 
    ast.UAdd: op.pos
}

def safe_eval_expr(expr: str):
    """Safely evaluate a mathematical string expression."""
    def _eval(node):
        if isinstance(node, ast.Num):  # Number
            return node.n
        elif isinstance(node, ast.BinOp):  # <left> <operator> <right>
            return ALLOWED_OPERATORS[type(node.op)](_eval(node.left), _eval(node.right))
        elif isinstance(node, ast.UnaryOp):  # -<number> or +<number>
            return ALLOWED_OPERATORS[type(node.op)](_eval(node.operand))
        else:
            raise TypeError(f"Unsupported mathematical operation: {node.__class__.__name__}")

    # Remove spaces and parse string into an AST tree
    clean_expr = expr.replace(" ", "")
    return _eval(ast.parse(clean_expr, mode='eval').body)

async def calculate_expression(expression: str) -> str:
    """
    Evaluate mathematical expressions securely and return the exact numeric result.

    Args:
        expression: The math string to calculate (e.g., '2 + 2', '(45 * 12) / 3', '2**10').
    """
    try:
        # Run the safe evaluation
        result = safe_eval_expr(expression)
        print("calculator called!!!")
        
        # Return the output in a clean JSON format matching your style
        return f'{{"expression": "{expression}", "result": {result}}}'
        
    except ZeroDivisionError:
        return '{"error": "Math Error: Division by zero is undefined."}'
    except Exception as e:
        return f'{{"error": "Invalid expression or unsupported operator: {str(e)}"}}'