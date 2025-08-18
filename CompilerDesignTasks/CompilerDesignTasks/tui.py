from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Button, Static, Input, TextArea
from textual.containers import VerticalScroll

from .grammar import Grammar
from .parser import Parser

class ParserTaskV2_4App(App):
    """A Textual app for compiler design tasks."""

    CSS_PATH = "tui.css"

    def __init__(self):
        super().__init__()
        self.example_counter = 0
        self.examples = [
            # LL(1) and Quasi-Simple (but not Simple) - Expression Grammar
            {
                "grammar": "E -> T E'\nE' -> + T E' | epsilon\nT -> F T'\nT' -> * F T' | epsilon\nF -> ( E ) | id",
                "start_symbol": "E",
                "input_string": "id * id + id"
            },
            # LL(1) and Quasi-Simple (but not Simple) - If-Else Grammar
            {
                "grammar": "S -> i E t S S'\nS' -> e S | epsilon\nE -> b",
                "start_symbol": "S",
                "input_string": "i b t a"
            },
            # Simple (and thus LL(1) and Quasi-Simple) - Example 1
            {
                "grammar": "S -> a S | b",
                "start_symbol": "S",
                "input_string": "a a b"
            },
            # Simple (and thus LL(1) and Quasi-Simple) - Example 2
            {
                "grammar": "A -> x A | y",
                "start_symbol": "A",
                "input_string": "x y"
            },
            # Not Simple, Quasi-Simple (user's def), or LL(1) - Example 1
            {
                "grammar": "S -> A B\nA -> a | epsilon\nB -> a | b",
                "start_symbol": "S",
                "input_string": "a a"
            },
            # Not Simple, Quasi-Simple (user's def), or LL(1) - Example 2
            {
                "grammar": "S -> A B\nA -> c | epsilon\nB -> c | d",
                "start_symbol": "S",
                "input_string": "c c"
            }
        ]

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        yield Footer()
        with VerticalScroll(id="main-container"):
            yield Static("Grammar:", classes="label")
            yield TextArea(id="grammar-input", classes="input-area")
            yield Static("Start Symbol:", classes="label")
            yield Input(id="start-symbol-input", placeholder="E.g., E")
            yield Static("Input String:", classes="label")
            yield Input(id="input-string", placeholder="E.g., id * id + id")
            yield Button("Classify Grammar", id="classify-button", variant="primary")
            yield Button("Parse Input", id="parse-button", variant="success")
            yield Button("Test Examples", id="test-examples-button", variant="warning")
            yield Static(id="results-output", classes="results-box")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        if event.button.id == "test-examples-button":
            example = self.examples[self.example_counter]
            self.query_one("#grammar-input").text = example["grammar"]
            self.query_one("#start-symbol-input").value = example["start_symbol"]
            self.query_one("#input-string").value = example["input_string"]
            self.example_counter = (self.example_counter + 1) % len(self.examples)
            return

        grammar_string = self.query_one("#grammar-input").text
        start_symbol = self.query_one("#start-symbol-input").value
        results_output = self.query_one("#results-output")

        if not grammar_string or not start_symbol:
            results_output.update("Please provide a grammar and a start symbol.")
            return

        try:
            grammar = Grammar.from_string(grammar_string, start_symbol)
            parser = Parser(grammar)

            if event.button.id == "classify-button":
                if parser.is_simple():
                    results_output.update("Grammar is simple")
                elif parser.is_ll1():
                    results_output.update("Grammar is LL(1)")
                elif parser.is_quasi_simple():
                    results_output.update("Grammar is quasi-simple")
                else:
                    results_output.update("Grammar is not simple, quasi-simple, or LL(1)")
            
            elif event.button.id == "parse-button":
                input_string = self.query_one("#input-string").value
                if not input_string:
                    results_output.update("Please provide an input string to parse.")
                    return
                
                if parser.parse(input_string):
                    results_output.update("Input string accepted.")
                else:
                    results_output.update("Input string rejected.")

        except (ValueError, KeyError) as e:
            results_output.update(f"Error: {e}")

if __name__ == "__main__":
    app = ParserTaskV2_4App()
    app.run()
