import re
from typing import Iterable

from tokens import LexicalError, Token, TokenType


KEYWORDS = {
    "yo": TokenType.YO,
    "make": TokenType.MAKE,
    "plus": TokenType.PLUS,
    "minus": TokenType.MINUS,
    "times": TokenType.TIMES,
    "divide": TokenType.DIVIDE,
    "divided": TokenType.DIVIDE,
    "mod": TokenType.MOD,
    "equal": TokenType.EQUAL,
    "equals": TokenType.EQUAL,
    "not equal": TokenType.NOT_EQUAL,
    "notequal": TokenType.NOT_EQUAL,
    "less": TokenType.LESS,
    "less equal": TokenType.LESS_EQUAL,
    "lessequal": TokenType.LESS_EQUAL,
    "greater": TokenType.GREATER,
    "greater equal": TokenType.GREATER_EQUAL,
    "greaterequal": TokenType.GREATER_EQUAL,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
    "ask": TokenType.ASK,
    "say": TokenType.SAY,
    "if": TokenType.IF,
    "else": TokenType.ELSE,
    "while": TokenType.WHILE,
    "repeat": TokenType.REPEAT,
    "until": TokenType.UNTIL,
    "do": TokenType.DO,
    "then": TokenType.THEN,
    "end": TokenType.END,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
}

SYMBOLS = [
    (TokenType.LESS_EQUAL_SYMBOL, "<="),
    (TokenType.GREATER_EQUAL_SYMBOL, ">="),
    (TokenType.NOT_EQUAL_SYMBOL, "!="),
    (TokenType.EQUAL_SYMBOL, "=="),
    (TokenType.ASSIGN, "="),
    (TokenType.PLUS_SYMBOL, "+"),
    (TokenType.MINUS_SYMBOL, "-"),
    (TokenType.TIMES_SYMBOL, "*"),
    (TokenType.DIVIDE_SYMBOL, "/"),
    (TokenType.MOD_SYMBOL, "%"),
    (TokenType.LESS_SYMBOL, "<"),
    (TokenType.GREATER_SYMBOL, ">"),
    (TokenType.LPAREN, "("),
    (TokenType.RPAREN, ")"),
    (TokenType.COMMA, ","),
    (TokenType.SEMICOLON, ";"),
]


class Lexer:
    """Regex/DFA-style scanner: each successful scan advances a single deterministic state."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.index = 0
        self.line = 1
        self.column = 1
        self.errors: list[LexicalError] = []

    def _peek(self) -> str:
        return self.source[self.index] if self.index < len(self.source) else "\0"

    def _advance(self) -> str:
        char = self._peek()
        self.index += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _skip_ignored(self) -> None:
        while self._peek() != "\0":
            if self._peek().isspace():
                self._advance()
            elif self.source.startswith("//", self.index):
                while self._peek() not in ("\n", "\0"):
                    self._advance()
            elif self.source.startswith("/*", self.index):
                start_line, start_column = self.line, self.column
                self._advance()
                self._advance()
                while not self.source.startswith("*/", self.index) and self._peek() != "\0":
                    self._advance()
                if self._peek() == "\0":
                    self.errors.append(LexicalError(start_line, start_column,
                                                    "Unterminated block comment", "/*", "LEX_UNTERM_COMMENT"))
                    return
                self._advance()
                self._advance()
            else:
                break

    def _scan_string(self) -> Token:
        line, column = self.line, self.column
        quote = self._advance()
        chars: list[str] = []
        while self._peek() not in (quote, "\0"):
            char = self._advance()
            if char == "\\" and self._peek() != "\0":
                escaped = self._advance()
                chars.append({"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'"}.get(escaped, escaped))
            else:
                chars.append(char)
        if self._peek() == "\0":
            self.errors.append(LexicalError(line, column, "Unterminated string literal",
                                            "".join(chars), "LEX_UNTERM_STRING"))
            return Token(TokenType.INVALID, "".join(chars), line, column)
        self._advance()
        return Token(TokenType.STRING, "".join(chars), line, column)

    def _scan_number(self) -> Token:
        line, column = self.line, self.column
        start = self.index
        while self._peek().isdigit():
            self._advance()
        if self._peek() == "." and re.match(r"\d", self.source[self.index + 1:self.index + 2] or ""):
            self._advance()
            while self._peek().isdigit():
                self._advance()
            token_type = TokenType.FLOAT
        else:
            token_type = TokenType.INTEGER
        return Token(token_type, self.source[start:self.index], line, column)

    def _at_statement_start(self) -> bool:
        i = self.index - 1
        if i < 0:
            return True
        while i >= 0 and self.source[i] in " \t\r":
            i -= 1
        return i < 0 or self.source[i] == "\n" or self.source[i] in ";}"

    def _scan_word(self) -> Token:
        line, column = self.line, self.column
        start = self.index
        at_statement_start = self._at_statement_start()
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()
        lexeme = self.source[start:self.index]
        lowered = lexeme.lower()
        token_type = KEYWORDS.get(lowered)
        if token_type:
            return Token(token_type, lexeme, line, column)
        if lowered == "true":
            return Token(TokenType.TRUE, lexeme, line, column)
        if lowered == "false":
            return Token(TokenType.FALSE, lexeme, line, column)

        if at_statement_start:
            # Unknown words at statement starts are almost certainly informal keyword typos,
            # while words inside expressions remain valid identifiers.
            self.errors.append(LexicalError(line, column,
                                            f"Unknown keyword '{lexeme}'",
                                            lexeme, "LEX_UNKNOWN_KEYWORD"))
            return Token(TokenType.INVALID, lexeme, line, column)
        return Token(TokenType.IDENTIFIER, lexeme, line, column)

    def tokenize(self) -> tuple[list[Token], list[LexicalError]]:
        tokens: list[Token] = []
        while True:
            self._skip_ignored()
            if self._peek() == "\0":
                break
            line, column = self.line, self.column
            char = self._peek()
            if char in ('"', "'"):
                tokens.append(self._scan_string())
            elif char.isdigit():
                tokens.append(self._scan_number())
            elif char.isalpha() or char == "_":
                tokens.append(self._scan_word())
            else:
                matched = False
                for token_type, symbol in SYMBOLS:
                    if self.source.startswith(symbol, self.index):
                        for _ in symbol:
                            self._advance()
                        tokens.append(Token(token_type, symbol, line, column))
                        matched = True
                        break
                if not matched:
                    self._advance()
                    tokens.append(Token(TokenType.INVALID, char, line, column))
                    self.errors.append(LexicalError(line, column,
                                                    f"Invalid character '{char}'",
                                                    char, "LEX_INVALID_CHAR"))
        tokens.append(Token(TokenType.EOF, "", self.line, self.column))
        return tokens, self.errors
