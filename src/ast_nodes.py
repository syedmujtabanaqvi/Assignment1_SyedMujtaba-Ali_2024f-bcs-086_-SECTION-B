from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class ASTNode:
    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"type": self.__class__.__name__}
        for key, value in vars(self).items():
            data[key] = self._serialize(value)
        return data

    @classmethod
    def _serialize(cls, value: Any) -> Any:
        if isinstance(value, ASTNode):
            return value.to_dict()
        if isinstance(value, list):
            return [cls._serialize(item) for item in value]
        if isinstance(value, dict):
            return {key: cls._serialize(item) for key, item in value.items()}
        return value


@dataclass
class Identifier(ASTNode):
    name: str


@dataclass
class Literal(ASTNode):
    value: Any
    literal_type: str


@dataclass
class UnaryOp(ASTNode):
    operator: str
    operand: ASTNode


@dataclass
class BinaryOp(ASTNode):
    operator: str
    left: ASTNode
    right: ASTNode


@dataclass
class VarDecl(ASTNode):
    name: str
    initializer: ASTNode | None = None


@dataclass
class Assignment(ASTNode):
    name: str
    value: ASTNode


@dataclass
class InputStmt(ASTNode):
    name: str
    prompt: Literal | None = None


@dataclass
class OutputStmt(ASTNode):
    expressions: list[ASTNode] = field(default_factory=list)


@dataclass
class Block(ASTNode):
    statements: list[ASTNode] = field(default_factory=list)


@dataclass
class IfStmt(ASTNode):
    condition: ASTNode
    then_branch: Block
    else_branch: Block | None = None


@dataclass
class WhileStmt(ASTNode):
    condition: ASTNode
    body: Block


@dataclass
class RepeatStmt(ASTNode):
    body: Block
    condition: ASTNode


@dataclass
class ErrorNode(ASTNode):
    message: str
    line: int
    column: int


@dataclass
class Program(ASTNode):
    statements: list[ASTNode] = field(default_factory=list)
