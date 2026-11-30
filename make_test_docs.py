"""Формирует документацию по тестам: TEST_CASES.md (таблица всех тестов с описаниями).

Использование:  python make_test_docs.py
Описание каждого теста берётся из его docstring, тип (positive/negative) из маркера класса.
"""
import ast
import pathlib

TESTS_DIR = pathlib.Path(__file__).parent / "tests"
OUTPUT = pathlib.Path(__file__).parent / "TEST_CASES.md"


def marker_of(class_node):
    for decorator in class_node.decorator_list:
        text = ast.unparse(decorator)
        for name in ("positive", "negative"):
            if text.endswith(f"mark.{name}"):
                return name
    return ""


def module_sizes(tree):
    """Размеры списков и словарей, заданных на уровне модуля (например BAD_QUERIES)."""
    sizes = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name):
            if isinstance(node.value, (ast.List, ast.Tuple)):
                sizes[node.targets[0].id] = len(node.value.elts)
            elif isinstance(node.value, ast.Dict):
                sizes[node.targets[0].id] = len(node.value.keys)
    return sizes


def values_count(values, sizes):
    """Сколько значений передаётся в parametrize; None, если посчитать нельзя."""
    if isinstance(values, (ast.List, ast.Tuple)):
        return len(values.elts)
    if isinstance(values, ast.Name):
        return sizes.get(values.id)
    if isinstance(values, ast.Call):
        func = ast.unparse(values.func)
        if func == "list" and values.args:
            return values_count(values.args[0], sizes)
        if func == "range":
            arguments = [a.value for a in values.args if isinstance(a, ast.Constant)]
            return len(range(*arguments)) if arguments else None
        if func.endswith((".values", ".keys")):
            return sizes.get(func.rsplit(".", 1)[0])
    return None


def cases_count(function_node, sizes):
    """Сколько запусков даёт тест с @pytest.mark.parametrize (если количество можно определить)."""
    total = 1
    for decorator in function_node.decorator_list:
        if isinstance(decorator, ast.Call) and "parametrize" in ast.unparse(decorator.func):
            count = values_count(decorator.args[1], sizes) if len(decorator.args) > 1 else None
            if count is None:
                return None
            total *= count
    return total


def collect():
    rows = []
    for path in sorted(TESTS_DIR.glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sizes = module_sizes(tree)
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name.startswith("test_"):
                        rows.append((path.name, node.name, marker_of(node), item.name,
                                     cases_count(item, sizes), (ast.get_docstring(item) or "").strip()))
    return rows


def main():
    rows = collect()
    runs = sum(r[4] or 1 for r in rows)
    lines = ["# Тест-кейсы Shop API", "",
             f"Всего тестовых функций: {len(rows)}, запусков (с учётом параметров): {runs}.", "",
             "| Файл | Класс | Тип | Тест | Запусков | Описание |",
             "|------|-------|-----|------|----------|----------|"]
    for file, cls, marker, name, count, doc in rows:
        lines.append(f"| {file} | {cls} | {marker} | `{name}` | {count if count else '-'} | {doc} |")
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Записано {len(rows)} тестов в {OUTPUT.name}")


if __name__ == "__main__":
    main()
