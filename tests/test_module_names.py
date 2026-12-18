"""Chaque constante utilisée par un module de l'intégration y est définie ou importée.

`coordinator.py` importe Home Assistant et n'est donc pas chargé par les tests :
un `ACTION_OFF` utilisé sans être importé n'y lève qu'à l'exécution, au moment
d'armer Kevin. Ce test le voit à la lecture, sans Home Assistant.
"""

import ast
import builtins
import os

import pytest

_BASE = os.path.join(os.path.dirname(__file__), "..", "custom_components", "kevin")
_MODULES = sorted(f for f in os.listdir(_BASE) if f.endswith(".py"))


def _bound_names(tree: ast.Module) -> set[str]:
    names = set(dir(builtins))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names |= {(a.asname or a.name).split(".")[0] for a in node.names}
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.add(node.id)
    return names


@pytest.mark.parametrize("module", _MODULES)
def test_upper_case_names_are_bound(module):
    with open(os.path.join(_BASE, module), encoding="utf-8") as fp:
        tree = ast.parse(fp.read())
    bound = _bound_names(tree)
    unbound = {
        node.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Name)
        and isinstance(node.ctx, ast.Load)
        and node.id.isupper()
        and node.id not in bound
    }
    assert not unbound, f"{module} : nom(s) jamais importé(s) ni défini(s) : {sorted(unbound)}"
