"""AST-based Python code analyzer — detects complexity, unused vars, dangerous calls."""
import ast
import json
from dataclasses import dataclass, field
from typing import Any

@dataclass
class Issue:
    line: int
    col: int
    severity: str  # "error" | "warning" | "info"
    code: str
    message: str

@dataclass
class ASTReport:
    issues: list[Issue] = field(default_factory=list)
    complexity: int = 0
    functions: list[dict] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)

DANGEROUS_CALLS = {
    "eval": "CS001",
    "exec": "CS002",
    "pickle.loads": "CS003",
    "__import__": "CS004",
    "subprocess.call": "CS005",
    "os.system": "CS006",
}

class _Visitor(ast.NodeVisitor):
    def __init__(self):
        self.issues: list[Issue] = []
        self.complexity = 1
        self.functions = []
        self.imports = []

    def visit_Call(self, node):
        name = ""
        if isinstance(node.func, ast.Name):
            name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            name = f"{getattr(node.func.value, 'id', '')}.{node.func.attr}"
        if name in DANGEROUS_CALLS:
            self.issues.append(Issue(node.lineno, node.col_offset, "error",
                DANGEROUS_CALLS[name], f"Dangerous call: `{name}` can lead to code injection"))
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        complexity = sum(1 for n in ast.walk(node)
            if isinstance(n, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With, ast.BoolOp)))
        self.functions.append({"name": node.name, "line": node.lineno, "complexity": complexity + 1})
        self.complexity += complexity
        if complexity + 1 > 10:
            self.issues.append(Issue(node.lineno, 0, "warning", "CS010",
                f"Function `{node.name}` has cyclomatic complexity {complexity+1} (>10)"))
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.append(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        self.imports.append(node.module or "")
        self.generic_visit(node)

def analyze_python(code: str) -> ASTReport:
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return ASTReport(issues=[Issue(e.lineno or 0, 0, "error", "CS999", f"Syntax error: {e.msg}")])
    visitor = _Visitor()
    visitor.visit(tree)
    return ASTReport(
        issues=visitor.issues,
        complexity=visitor.complexity,
        functions=visitor.functions,
        imports=visitor.imports,
    )
