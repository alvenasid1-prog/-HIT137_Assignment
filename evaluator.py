from __future__ import annotations

from pathlib import Path
from typing import Any




def is_number_start(ch: str) -> bool:
    return ch.isdigit() or ch == "."


def read_number(text: str, start: int):
    i = start
    dot_count = 0
    digit_count = 0

    while i < len(text) and (text[i].isdigit() or text[i] == "."):
        if text[i] == ".":
            dot_count += 1
            if dot_count > 1:
                return None, start
        else:
            digit_count += 1
        i += 1

    number_text = text[start:i]

    # Reject a plain dot or anything without digits.
    if digit_count == 0 or number_text == ".":
        return None, start

    return number_text, i


def tokenize(expression: str):
    tokens = []
    i = 0

    while i < len(expression):
        ch = expression[i]

        if ch.isspace():
            i += 1
            continue

        if is_number_start(ch):
            number_text, new_i = read_number(expression, i)
            if number_text is None:
                return None
            tokens.append(("NUM", number_text))
            i = new_i
            continue

        if ch in "+-*/":
            tokens.append(("OP", ch))
            i += 1
            continue

        if ch == "(":
            tokens.append(("LPAREN", ch))
            i += 1
            continue

        if ch == ")":
            tokens.append(("RPAREN", ch))
            i += 1
            continue

        return None

    tokens.append(("END", ""))
    return tokens




def current_token(tokens, index: int):
    if index < len(tokens):
        return tokens[index]
    return ("END", "")





def starts_unary(tokens, index: int) -> bool:
    token_type, token_value = current_token(tokens, index)
    return (
        token_type == "NUM"
        or token_type == "LPAREN"
        or (token_type == "OP" and token_value == "-")
    )


def starts_implicit_factor(tokens, index: int) -> bool:
    token_type, _ = current_token(tokens, index)
    
    return token_type in {"NUM", "LPAREN"}



def parse_expression(tokens, index: int):
    left, index = parse_term(tokens, index)
    if left is None:
        return None, index

    while True:
        token_type, token_value = current_token(tokens, index)
        if token_type == "OP" and token_value in "+-":
            right, new_index = parse_term(tokens, index + 1)
            if right is None:
                return None, index
            left = ("bin", token_value, left, right)
            index = new_index
        else:
            break

    return left, index



def parse_term(tokens, index: int):
    left, index = parse_unary(tokens, index)
    if left is None:
        return None, index

    while True:
        token_type, token_value = current_token(tokens, index)

      
        if token_type == "OP" and token_value in "*/":
            right, new_index = parse_unary(tokens, index + 1)
            if right is None:
                return None, index
            left = ("bin", token_value, left, right)
            index = new_index
            continue

       
        if starts_implicit_factor(tokens, index):
            right, new_index = parse_unary(tokens, index)
            if right is None:
                return None, index
            left = ("bin", "*", left, right)
            index = new_index
            continue

        break

    return left, index



def parse_unary(tokens, index: int):
    token_type, token_value = current_token(tokens, index)

    if token_type == "OP" and token_value == "+":
        return None, index

    if token_type == "OP" and token_value == "-":
        operand, new_index = parse_unary(tokens, index + 1)
        if operand is None:
            return None, index
        return ("neg", operand), new_index

    return parse_primary(tokens, index)



def parse_primary(tokens, index: int):
    token_type, token_value = current_token(tokens, index)

    if token_type == "NUM":
        return ("num", token_value), index + 1

    if token_type == "LPAREN":
        node, new_index = parse_expression(tokens, index + 1)
        if node is None:
            return None, index

        closing_type, _ = current_token(tokens, new_index)
        if closing_type != "RPAREN":
            return None, index

        return node, new_index + 1

    return None, index



def parse(tokens):
    tree, index = parse_expression(tokens, 0)
    if tree is None:
        return None

    token_type, _ = current_token(tokens, index)
    if token_type != "END":
        return None

    return tree




def format_number_text(number_text: str) -> str:
    value = float(number_text)
    if value.is_integer():
        return str(int(value))
    return f"{value:.4f}".rstrip("0").rstrip(".")



def tree_to_string(node) -> str:
    kind = node[0]

    if kind == "num":
        return format_number_text(node[1])

    if kind == "neg":
        return f"(neg {tree_to_string(node[1])})"

    if kind == "bin":
        _, op, left, right = node
        return f"({op} {tree_to_string(left)} {tree_to_string(right)})"

    raise ValueError("Unknown node type")



def evaluate_tree(node):
    kind = node[0]

    if kind == "num":
        return float(node[1])

    if kind == "neg":
        return -evaluate_tree(node[1])

    if kind == "bin":
        _, op, left, right = node
        left_value = evaluate_tree(left)
        right_value = evaluate_tree(right)

        if op == "+":
            return left_value + right_value
        if op == "-":
            return left_value - right_value
        if op == "*":
            return left_value * right_value
        if op == "/":
            if right_value == 0:
                raise ZeroDivisionError("division by zero")
            return left_value / right_value

    raise ValueError("Invalid expression tree")



def tokens_to_string(tokens) -> str:
    parts = []
    for token_type, token_value in tokens:
        if token_type == "END":
            parts.append("[END]")
        else:
            parts.append(f"[{token_type}:{token_value}]")
    return " ".join(parts)



def format_result(value: float) -> str:
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.4f}"



def evaluate_file(input_path: str) -> list[dict]:
    input_file = Path(input_path)
    output_file = input_file.with_name("output.txt")

    results: list[dict[str, Any]] = []
    output_blocks = []

    with open(input_file, "r", encoding="utf-8") as file:
        lines = file.readlines()

    for raw_line in lines:
        expression = raw_line.rstrip("\n").rstrip("\r")

        # Skip fully blank lines so they do not create empty ERROR blocks.
        if expression.strip() == "":
            continue

        tokens = tokenize(expression)

        if tokens is None:
            result_dict = {
                "input": expression,
                "tree": "ERROR",
                "tokens": "ERROR",
                "result": "ERROR",
            }
        else:
            tree = parse(tokens)

            if tree is None:
                result_dict = {
                    "input": expression,
                    "tree": "ERROR",
                    "tokens": "ERROR",
                    "result": "ERROR",
                }
            else:
                tree_string = tree_to_string(tree)
                token_string = tokens_to_string(tokens)

                try:
                    value = evaluate_tree(tree)
                    result_dict = {
                        "input": expression,
                        "tree": tree_string,
                        "tokens": token_string,
                        "result": float(value),
                    }
                except Exception:
                    result_dict = {
                        "input": expression,
                        "tree": tree_string,
                        "tokens": token_string,
                        "result": "ERROR",
                    }

        results.append(result_dict)

        result_text = (
            format_result(result_dict["result"])
            if result_dict["result"] != "ERROR"
            else "ERROR"
        )

        block = (
            f"Input: {result_dict['input']}\n"
            f"Tree: {result_dict['tree']}\n"
            f"Tokens: {result_dict['tokens']}\n"
            f"Result: {result_text}"
        )
        output_blocks.append(block)

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n\n".join(output_blocks))

    return results


if __name__ == "__main__":
   
    default_input = "sample_input.txt"
    try:
        results = evaluate_file(default_input)
        print(f"Processed {len(results)} expression(s). Output written to output.txt")
    except FileNotFoundError:
        print("sample_input.txt not found. Call evaluate_file(input_path) with a valid file.")
