
from dataclasses import dataclass, field
from typing import Set, Dict, List

@dataclass
class Grammar:
    """Represents a formal grammar."""
    non_terminals: Set[str] = field(default_factory=set)
    terminals: Set[str] = field(default_factory=set)
    start_symbol: str = ""
    productions: Dict[str, List[List[str]]] = field(default_factory=dict)

    def __post_init__(self):
        """Validates the grammar after initialization."""
        if self.start_symbol not in self.non_terminals:
            raise ValueError("Start symbol must be a non-terminal.")

    def add_production(self, non_terminal: str, production: List[str]):
        """Adds a production to the grammar."""
        if non_terminal not in self.non_terminals:
            self.non_terminals.add(non_terminal)
        
        for symbol in production:
            if symbol[0].isupper() and symbol not in self.terminals and symbol not in self.non_terminals:
                self.non_terminals.add(symbol)
            elif not symbol[0].isupper() and symbol not in self.terminals:
                self.terminals.add(symbol)

        if non_terminal not in self.productions:
            self.productions[non_terminal] = []
        
        self.productions[non_terminal].append(production)

    @classmethod
    def from_string(cls, grammar_string: str, start_symbol: str):
        """Creates a Grammar object from a string representation."""
        non_terminals = set()
        terminals = set()
        productions = {}

        lines = grammar_string.strip().split('\n')
        for line in lines:
            if not line:
                continue
            
            head, body = line.split("->")
            head = head.strip()
            
            if head not in non_terminals:
                non_terminals.add(head)

            if head not in productions:
                productions[head] = []

            alternatives = body.split("|")
            for alt in alternatives:
                symbols = alt.strip().split()
                productions[head].append(symbols)
                for symbol in symbols:
                    if symbol[0].isupper() and symbol not in terminals:
                        non_terminals.add(symbol)
                    elif symbol != 'epsilon':
                        terminals.add(symbol)
        
        return cls(
            non_terminals=non_terminals,
            terminals=terminals,
            start_symbol=start_symbol,
            productions=productions
        )
