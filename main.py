
"""
MiniLang lexical analyzer (Python)

What it does:
- Tokenizes a small imperative language (MiniLang) with: identifiers, integer literals,
  keywords (if, else, while, print, int), operators, delimiters, and comments.
- Produces a stream of Token(type, value, line, column) printed to stdout for testing.
- Skips whitespace and comments. Reports lexical errors with line/column info.
"""

import re
import sys
from dataclasses import dataclass
from typing import Iterator, List, Optional

# Token dataclass
@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int

    def __repr__(self):
        return f"Token(type={self.type!r}, value={self.value!r}, line={self.line}, col={self.column})"


# Keywords
KEYWORDS = {"if", "else", "while", "print", "int"}

# Token specification as (NAME, REGEX) in priority order
TOKEN_SPECIFICATION = [
    # Comments (must come before DIV operator)
    ("ML_COMMENT", r"/\*[\s\S]*?\*/"),        # multi-line comment (non-greedy)
    ("SL_COMMENT", r"//.*"),                    # single-line comment

    # Whitespace and newline
    ("NEWLINE", r"\n"),                        # line endings (track line/col)
    ("SKIP", r"[ \t\r]+"),                    # skip spaces, tabs, carriage returns

    # Operators (longer ones first)
    ("EQ", r"=="),
    ("NEQ", r"!="),
    ("LE", r"<="),
    ("GE", r">="),
    ("ASSIGN", r"="),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("TIMES", r"\*"),
    ("DIV", r"/"),
    ("LT", r"<"),
    ("GT", r">") ,

    # Delimiters
    ("SEMI", r";"),
    ("COMMA", r","),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),

    # Literals and identifiers
    ("INT_LIT", r"\d+"),                       # integer literal
    ("ID", r"[A-Za-z_][A-Za-z0-9_]*"),         # identifiers

    # Any other single character (error)
    ("MISMATCH", r".")
]

# Build the master regex
master_regex = "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPECIFICATION)
MASTER_RE = re.compile(master_regex)


def tokenize(code: str) -> Iterator[Token]:
    """Tokenize the input code string, yielding Token objects.

    The function keeps track of line and column numbers. It skips whitespace and
    comments. On an illegal character it yields a token of type 'ERROR' with the
    offending character and position.
    """
    line = 1
    line_start = 0
    pos = 0
    mo = MASTER_RE.match(code, pos)
    while mo is not None:
        kind = mo.lastgroup
        lexeme = mo.group(kind)
        start = mo.start()
        # compute column as 1-based index
        column = start - line_start + 1

        if kind == "NEWLINE":
            line += 1
            line_start = mo.end()
            # We don't emit NEWLINE tokens for parser; continue scanning
        elif kind == "SKIP" or kind == "ML_COMMENT" or kind == "SL_COMMENT":
            # Skip whitespace and comments, but update line/line_start if there are newlines inside
            if "\n" in lexeme:
                # Count newlines inside (possible for ML_COMMENT)
                n_newlines = lexeme.count("\n")
                line += n_newlines
                # set line_start to position after the last newline inside lexeme
                last_nl = lexeme.rfind("\n")
                line_start = mo.start() + last_nl + 1
        elif kind == "ID":
            tok_type = "KEYWORD" if lexeme in KEYWORDS else "ID"
            yield Token(tok_type, lexeme, line, column)
        elif kind == "INT_LIT":
            yield Token("INT_LIT", lexeme, line, column)
        elif kind == "MISMATCH":
            # Illegal character. Report as ERROR token
            yield Token("ERROR", lexeme, line, column)
        else:
            # Operators, delimiters, comparisons: emit token with same name
            yield Token(kind, lexeme, line, column)

        pos = mo.end()
        mo = MASTER_RE.match(code, pos)

    # If we didn't reach end, there is an unexpected chunk (shouldn't happen with MISMATCH)
    if pos != len(code):
        remainder = code[pos:pos+20]
        yield Token("ERROR", remainder, line, len(code) - line_start + 1)


# Simple command-line interface for quick testing
def main(argv: Optional[List[str]] = None) -> None:
    argv = argv if argv is not None else sys.argv
    if len(argv) < 2:
        print("Usage: python3 MiniLang_lexer.py <source-file>")
        print("Runs a tokenizer and prints tokens to stdout.")
        # Demonstrate on a tiny example
        sample = """
        // sample MiniLang
        x = 5;
        y = x + 3 * (10 - 2);
        if (y >= 20) { print(y); } else { x = 0; }
        /* multi-line
           comment */
        """
        code = sample
    else:
        with open(argv[1], "r", encoding="utf-8") as f:
            code = f.read()

    for tok in tokenize(code):
        print(tok)


if __name__ == "__main__":
    main()

