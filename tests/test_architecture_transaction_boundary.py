import ast
from pathlib import Path


FORBIDDEN_TRANSACTION_METHODS = {"commit", "rollback"}


def _find_forbidden_transaction_calls(source_code: str) -> list[tuple[str, int]]:
    tree = ast.parse(source_code)
    violations: list[tuple[str, int]] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr not in FORBIDDEN_TRANSACTION_METHODS:
            continue

        target = ast.unparse(node.func.value) if hasattr(ast, "unparse") else "<unknown>"
        line = getattr(node, "lineno", -1)
        violations.append((f"{target}.{node.func.attr}()", line))

    return violations


def test_rotas_nao_controlam_transacao_diretamente() -> None:
    routes_dir = Path(__file__).resolve().parents[1] / "app" / "api" / "routes"
    route_files = sorted(routes_dir.glob("*.py"))
    assert route_files, "Nenhuma rota encontrada para validação arquitetural."

    violations: list[str] = []

    for route_file in route_files:
        source_code = route_file.read_text(encoding="utf-8")
        forbidden_calls = _find_forbidden_transaction_calls(source_code)
        for call_repr, line in forbidden_calls:
            violations.append(f"{route_file.name}:{line} contém chamada `{call_repr}`")

    assert not violations, (
        "Transação deve ficar no use case; a rota só deve orquestrar entrada/saída. "
        + " | ".join(violations)
    )
