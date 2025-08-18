import sys
import os

# Add the parent directory of CompilerDesignTasks to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from CompilerDesignTasks.grammar import Grammar
from CompilerDesignTasks.parser import Parser

grammar_string = """
S -> A B
A -> a | epsilon
B -> a | b
"""
start_symbol = "S"

try:
    grammar = Grammar.from_string(grammar_string, start_symbol)
    parser = Parser(grammar)

    print(f"Grammar: {grammar_string}")
    print(f"Start Symbol: {start_symbol}")
    print("\nClassification:")

    if parser.is_simple():
        print("Grammar is simple")
    elif parser.is_ll1():
        print("Grammar is LL(1)")
    elif parser.is_quasi_simple():
        print("Grammar is quasi-simple")
    else:
        print("Grammar is not simple, quasi-simple, or LL(1)")

except Exception as e:
    print(f"An error occurred: {e}")
