from ast_nodes import ASTNode


def ast_to_text(node: ASTNode, prefix: str = "", is_last: bool = True) -> str:
    node_type = node.__class__.__name__
    label = f"{node_type}: type={node_type}"
    branch = "└── " if is_last else "├── "
    if hasattr(node, "__dict__"):
        details = []
        for key, value in vars(node).items():
            if isinstance(value, (str, int, float, bool)) or value is None:
                details.append(f"{key}={value!r}")
        if node_type == "OutputStmt":
            expressions = getattr(node, "expressions", [])
            details.append(f"expression_count={len(expressions)}")
        if node_type == "Block":
            statements = getattr(node, "statements", [])
            details.append(f"statement_count={len(statements)}")
        if node_type == "Program":
            statements = getattr(node, "statements", [])
            details.append(f"statement_count={len(statements)}")
        if details:
            label += " | " + ", ".join(details)

    lines = [prefix + branch + label]
    child_prefix = prefix + ("    " if is_last else "│   ")
    children = []
    for key, value in vars(node).items():
        if isinstance(value, ASTNode):
            children.append((key, value))
        elif isinstance(value, list):
            children.extend((key + f"[{index}]", child)
                            for index, child in enumerate(value)
                            if isinstance(child, ASTNode))
        elif isinstance(value, dict):
            continue
    for index, (key, child) in enumerate(children):
        child_is_last = index == len(children) - 1
        lines.append(child_prefix + ("└── " if child_is_last else "├── ") + key)
        lines.extend(ast_to_text(
            child,
            child_prefix + ("    " if child_is_last else "│   "),
            True,
        ).splitlines())
    return "\n".join(lines)
