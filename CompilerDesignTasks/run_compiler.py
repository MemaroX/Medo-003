import sys
import os

# Get the absolute path of the script's directory
script_dir = os.path.dirname(os.path.abspath(__file__))

# Add the script's directory to the Python path
sys.path.insert(0, script_dir)

from CompilerDesignTasks.lexer import Lexer
from CompilerDesignTasks.grammar import Grammar
from CompilerDesignTasks.parser import Parser

def main():
    """The main entry point for the compiler."""
    try:
        # Define file paths relative to the script's directory
        input_path = os.path.join(script_dir, "input.txt")
        tokens_path = os.path.join(script_dir, "tokens.txt")
        result_path = os.path.join(script_dir, "result.txt")

        # 1. Read input from input.txt
        with open(input_path, "r") as f:
            input_text = f.read()

        # 2. Use the Lexer to create tokens
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()

        # 3. Write the tokens to tokens.txt
        with open(tokens_path, "w") as f:
            f.write(" ".join(tokens))

        # 4. Use the Parser to parse the tokens
        grammar_string = """
        E -> T E_prime
        E_prime -> + T E_prime | epsilon
        T -> F T_prime
        T_prime -> * F T_prime | epsilon
        F -> ( E ) | id
        """
        start_symbol = "E"

        grammar = Grammar.from_string(grammar_string, start_symbol)
        parser = Parser(grammar)

        # 5. Parse the tokens
        result = parser.parse(" ".join(tokens))

        # 6. Write the result to result.txt
        with open(result_path, "w") as f:
            if result:
                f.write("accepted")
            else:
                f.write("rejected")
        
        print("Compilation process completed successfully.")
        print(f"Input read from: {input_path}")
        print(f"Tokens written to: {tokens_path}")
        print(f"Result written to: {result_path}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
