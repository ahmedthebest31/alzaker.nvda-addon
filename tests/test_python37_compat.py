import ast
import pathlib

PACKAGE = pathlib.Path(__file__).resolve().parent.parent / "alzaker" / "globalPlugins" / "alzaker"


def test_every_module_defers_its_annotations():
	for path in sorted(PACKAGE.glob("*.py")):
		first_code_line = next(line for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
		assert first_code_line == "from __future__ import annotations", path.name


def test_sources_parse_with_the_python_37_grammar():
	for path in sorted(PACKAGE.glob("*.py")):
		ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 7))
