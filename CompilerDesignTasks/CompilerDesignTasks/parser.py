from .grammar import Grammar

class Parser:
    """A parser that can classify and parse grammars."""

    def __init__(self, grammar: Grammar):
        self.grammar = grammar
        self.first_sets = {}
        self.follow_sets = {}
        self.parsing_table = {}
        self._compute_first_sets()
        self._compute_follow_sets()
        self._create_parsing_table()

    def is_simple(self) -> bool:
        """Checks if the grammar is simple."""
        # 1. Must be in GNF (approximated as starting with a terminal)
        for non_terminal in self.grammar.non_terminals:
            for production in self.grammar.productions[non_terminal]:
                if not production or production[0] not in self.grammar.terminals:
                    return False

        # 2. FIRST sets of productions for a non-terminal must be disjoint
        for non_terminal in self.grammar.non_terminals:
            productions = self.grammar.productions[non_terminal]
            for i in range(len(productions)):
                for j in range(i + 1, len(productions)):
                    first_i = self._first_of_sequence(productions[i])
                    first_j = self._first_of_sequence(productions[j])
                    if not first_i.isdisjoint(first_j):
                        return False
        return True

    def is_quasi_simple(self) -> bool:
        """Checks if the grammar is quasi-simple based on user's definition."""
        # 1. Each production must be of the form A -> aB or A -> epsilon
        for non_terminal in self.grammar.non_terminals:
            for production in self.grammar.productions[non_terminal]:
                if not production or (production[0] not in self.grammar.terminals and production != ['epsilon']):
                    return False

        # 2. FIRST sets of productions for a non-terminal must be disjoint
        for non_terminal in self.grammar.non_terminals:
            productions = self.grammar.productions[non_terminal]
            for i in range(len(productions)):
                for j in range(i + 1, len(productions)):
                    first_i = self._first_of_sequence(productions[i])
                    first_j = self._first_of_sequence(productions[j])
                    if not first_i.isdisjoint(first_j):
                        return False
        return True

    def is_ll1(self) -> bool:
        """Checks if the grammar is LL(1)."""
        for non_terminal in self.grammar.non_terminals:
            productions = self.grammar.productions[non_terminal]
            for i in range(len(productions)):
                for j in range(i + 1, len(productions)):
                    first_i = self._first_of_sequence(productions[i])
                    first_j = self._first_of_sequence(productions[j])

                    if not first_i.isdisjoint(first_j):
                        return False

                    if 'epsilon' in first_i:
                        if not first_j.isdisjoint(self.follow_sets[non_terminal]):
                            return False
                    
                    if 'epsilon' in first_j:
                        if not first_i.isdisjoint(self.follow_sets[non_terminal]):
                            return False
        return True

    def _compute_first_sets(self):
        """Computes the FIRST sets for all non-terminals."""
        for non_terminal in self.grammar.non_terminals:
            self.first_sets[non_terminal] = set()

        while True:
            updated = False
            for non_terminal in self.grammar.non_terminals:
                for production in self.grammar.productions.get(non_terminal, []):
                    first_of_production = self._first_of_sequence(production)
                    if not first_of_production.issubset(self.first_sets[non_terminal]):
                        self.first_sets[non_terminal].update(first_of_production)
                        updated = True
            if not updated:
                break

    def _first_of_sequence(self, sequence: list[str]) -> set[str]:
        """Computes the FIRST set of a sequence of symbols."""
        first_set = set()
        for symbol in sequence:
            if symbol in self.grammar.terminals:
                first_set.add(symbol)
                return first_set
            elif symbol in self.grammar.non_terminals:
                first_set.update(self.first_sets[symbol] - {'epsilon'})
                if 'epsilon' not in self.first_sets[symbol]:
                    return first_set
            elif symbol == 'epsilon':
                first_set.add('epsilon')
                return first_set
        first_set.add('epsilon')
        return first_set

    def _compute_follow_sets(self):
        """Computes the FOLLOW sets for all non-terminals."""
        for non_terminal in self.grammar.non_terminals:
            self.follow_sets[non_terminal] = set()

        self.follow_sets[self.grammar.start_symbol].add('$')

        while True:
            updated = False
            for non_terminal in self.grammar.non_terminals:
                for production in self.grammar.productions.get(non_terminal, []):
                    for i, symbol in enumerate(production):
                        if symbol in self.grammar.non_terminals:
                            if i + 1 < len(production):
                                next_symbol_first = self._first_of_sequence(production[i+1:])
                                if not (next_symbol_first - {'epsilon'}).issubset(self.follow_sets[symbol]):
                                    self.follow_sets[symbol].update(next_symbol_first - {'epsilon'})
                                    updated = True
                                if 'epsilon' in next_symbol_first:
                                    if not self.follow_sets[non_terminal].issubset(self.follow_sets[symbol]):
                                        self.follow_sets[symbol].update(self.follow_sets[non_terminal])
                                        updated = True
                            else:
                                if not self.follow_sets[non_terminal].issubset(self.follow_sets[symbol]):
                                    self.follow_sets[symbol].update(self.follow_sets[non_terminal])
                                    updated = True
            if not updated:
                break

    def _create_parsing_table(self):
        """Creates the LL(1) parsing table."""
        for non_terminal in self.grammar.non_terminals:
            self.parsing_table[non_terminal] = {}
            for production in self.grammar.productions.get(non_terminal, []):
                first_of_production = self._first_of_sequence(production)
                for terminal in first_of_production - {'epsilon'}:
                    self.parsing_table[non_terminal][terminal] = production
                if 'epsilon' in first_of_production:
                    for terminal in self.follow_sets[non_terminal]:
                        self.parsing_table[non_terminal][terminal] = production

    def parse(self, input_string: str) -> bool:
        """Parses an input string according to the grammar."""
        if not self.is_ll1():
            print("Grammar is not LL(1), cannot parse.")
            return False

        stack = [self.grammar.start_symbol, '$']
        input_tokens = input_string.split() + ['$']
        input_idx = 0

        while len(stack) > 0:
            top_of_stack = stack[0]
            current_input = input_tokens[input_idx]

            if top_of_stack == current_input:
                stack.pop(0)
                input_idx += 1
            elif top_of_stack in self.grammar.terminals:
                return False
            elif top_of_stack in self.grammar.non_terminals:
                if current_input in self.parsing_table.get(top_of_stack, {}):
                    production = self.parsing_table[top_of_stack][current_input]
                    stack.pop(0)
                    if production != ['epsilon']:
                        stack = production + stack
                else:
                    return False
            else:
                return False
        return True
