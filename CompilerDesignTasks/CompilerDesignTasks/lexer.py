import re

class Lexer:
    """A simple lexer for a basic expression language."""

    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.tokens = []

    def tokenize(self) -> list[str]:
        """Tokenizes the input text."""
        while self.pos < len(self.text):
            if self.text[self.pos].isspace():
                self.pos += 1
                continue

            if self.text[self.pos].isalpha():
                self.tokens.append("id")
                while self.pos < len(self.text) and self.text[self.pos].isalnum():
                    self.pos += 1
                continue

            if self.text[self.pos] in ['+', '*', '(', ')', ';']:
                self.tokens.append(self.text[self.pos])
                self.pos += 1
                continue

            raise ValueError(f"Invalid character: {self.text[self.pos]}")
        
        return self.tokens
