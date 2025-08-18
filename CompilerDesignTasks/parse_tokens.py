import sys
import os

# Add the parent directory of CompilerDesignTasks to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from CompilerDesignTasks.grammar import Grammar
from CompilerDesignTasks.parser import Parser

# Define the grammar
grammar_string = """
E -> T E_prime
E_prime -> + T E_prime | epsilon
T -> F T_prime
T_prime -> * F T_prime | epsilon
F -> ( E ) | id
"""
start_symbol = "E"

# Define the input string of tokens
input_string = "id * id + id"

try:
    # Create the grammar and parser
    grammar = Grammar.from_string(grammar_string, start_symbol)
    parser = Parser(grammar)

    # Print the grammar and input
    print("--- Grammar ---")
    print(grammar_string)
    print(f"Start Symbol: {start_symbol}")
    print("\n--- Input Tokens ---")
    print(input_string)

    # Parse the input string
    print("\n--- Parsing Result ---")
    if parser.parse(input_string):
        print("Input string accepted.")
    else:
        print("Input string rejected.")

except Exception as e:
    print(f"An error occurred: {e}")
