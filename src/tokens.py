from dataclasses import dataclass, asdict
from typing import Any


class TokenType:
    YO = "YO"
    MAKE = "MAKE"
    PLUS = "PLUS"
    MINUS = "MINUS"
    TIMES = "TIMES"
    DIVIDE = "DIVIDE"
    MOD = "MOD"
    EQUAL = "EQUAL"
    NOT_EQUAL = "NOT_EQUAL"
    LESS = "LESS"
    LESS_EQUAL = "LESS_EQUAL"
    GREATER = "GREATER"
    GREATER_EQUAL = "GREATER_EQUAL"
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    ASK = "ASK"
    SAY = "SAY"
    IF = "IF"
    ELSE = "ELSE"
    WHILE = "WHILE"
    REPEAT = "REPEAT"
    UNTIL = "UNTIL"
    DO = "DO"
    THEN = "THEN"
    END = "END"
    TRUE = "TRUE"
    FALSE = "FALSE"

    IDENTIFIER = "IDENTIFIER"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    STRING = "STRING"
    ASSIGN = "ASSIGN"
    PLUS_SYMBOL = "PLUS_SYMBOL"
    MINUS_SYMBOL = "MINUS_SYMBOL"
    TIMES_SYMBOL = "TIMES_SYMBOL"
    DIVIDE_SYMBOL = "DIVIDE_SYMBOL"
    MOD_SYMBOL = "MOD_SYMBOL"
    EQUAL_SYMBOL = "EQUAL_SYMBOL"
    NOT_EQUAL_SYMBOL = "NOT_EQUAL_SYMBOL"
    LESS_SYMBOL = "LESS_SYMBOL"
    LESS_EQUAL_SYMBOL = "LESS_EQUAL_SYMBOL"
    GREATER_SYMBOL = "GREATER_SYMBOL"
    GREATER_EQUAL_SYMBOL = "GREATER_EQUAL_SYMBOL"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    COMMA = "COMMA"
    SEMICOLON = "SEMICOLON"
    INVALID = "INVALID"
    EOF = "EOF"


@dataclass(frozen=True)
class Token:
    type: str
    lexeme: str
    line: int
    column: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class LexicalError:
    line: int
    column: int
    message: str
    lexeme: str
    code: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
