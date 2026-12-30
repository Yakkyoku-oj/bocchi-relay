"""Build standalone CLIs using only the selected, validated source snapshot."""
import ast
import io
import sys
import tokenize

from shared_files import EXECUTE, PUBLISH

MANAGER = "document-issue-manager"
DASHBOARD_INPUTS = {
    EXECUTE: ("audit_bundle", "bocchi_markdown"),
    MANAGER: ("document_issue_manager", "candidate_parser", "candidate_review"),
}

# No module discovery. Resolve only these local imports within the same package.
DEPENDENCIES = {
    "initialize_governance": ("bocchi_markdown",),
    "migrate_to_v1": ("initialize_governance",),
    "audit_bundle": ("bocchi_markdown",),
    "document_issue_manager": ("candidate_parser", "candidate_review"),
    "check_migration": ("verify_history",),
}


def indent_source(source):
    """Indent code without inserting whitespace into multiline string literals."""
    literal = set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.start[0] != token.end[0]:
            literal.update(range(token.start[0] + 1, token.end[0] + 1))
    return "".join(line if n in literal or not line.strip() else "    " + line
                   for n, line in enumerate(source.splitlines(keepends=True), 1))


def encapsulate(module, source, names):
    """Each imported module has its own scope. Bind only the requested names."""
    body = ast.parse(source).body
    defined = {s.name for s in body if isinstance(s, (ast.ClassDef, ast.FunctionDef))}
    defined.update(t.id for s in body if isinstance(s, ast.Assign)
                   for t in s.targets if isinstance(t, ast.Name))
    if not set(names) <= defined:
        raise ValueError("missing standalone export")
    exports = ", ".join(names) + ","
    factory = "_relay_" + module
    return (f"def {factory}():\n{indent_source(source)}\n    return {exports}\n"
            f"{exports} = {factory}()\ndel {factory}\n")


def assemble(files, module, *, embedded=False, replacements=None):
    source = files[f"scripts/{module}.py"].decode("utf-8-sig")
    lines = source.splitlines(keepends=True)
    required = set(DEPENDENCIES.get(module, ()))
    for node in ast.parse(source).body:
        replacement = ""
        if isinstance(node, ast.ImportFrom) and node.module in required:
            if node.level or any(alias.asname or alias.name == "*" for alias in node.names):
                raise ValueError("unsupported standalone import")
            required.remove(node.module)
            helper = assemble(files, node.module, embedded=True)
            replacement = encapsulate(node.module, helper, [a.name for a in node.names])
        elif isinstance(node, ast.ImportFrom) and node.module == "__future__":
            # Use native 3.10 annotations even when an import-by-path loader does
            # not register the module in sys.modules before loading dataclasses.
            if [a.name for a in node.names] != ["annotations"]:
                raise ValueError("unsupported compiler directive")
        elif module == "check_migration" and isinstance(node, ast.Expr) and (
                ast.get_source_segment(source, node) == "sys.path.insert(0, str(Path(__file__).resolve().parent))"):
            pass
        elif embedded and isinstance(node, ast.If) and ast.unparse(node.test) == "__name__ == '__main__'":
            pass
        elif embedded and isinstance(node, ast.FunctionDef) and node.name in (
                "main", "update_master", "write_candidates", "apply_files"):
            pass
        elif isinstance(node, ast.FunctionDef) and replacements and node.name in replacements:
            replacement = replacements.pop(node.name)
        else:
            continue
        # Preserve original line indices until all multiline imports are replaced.
        lines[node.lineno - 1] = replacement
        for index in range(node.lineno, node.end_lineno):
            lines[index] = ""
    if required or replacements:
        raise ValueError("missing standalone dependency")
    return "".join(lines)


def dashboard(packages):
    """Replace the development-only subprocess and file adapters at build time."""
    files = packages[PUBLISH]
    template = files["scripts/dashboard.html"].decode().replace("\r\n", "\n")
    if (not template.startswith("<!doctype html>\n<!-- bocchi-for-loop dashboard -->\n")
            or not template.rstrip().endswith("</html>") or template.count("@@BOCCHI_DATA@@") != 1
            or 'id="dashboard-data">@@BOCCHI_DATA@@</script>' not in template):
        raise ValueError("incomplete dashboard template")
    audit = assemble(packages[EXECUTE], "audit_bundle", embedded=True)
    manager = assemble(packages[MANAGER], "document_issue_manager", embedded=True)
    return assemble(files, "generate_dashboard", replacements={
        "sibling": encapsulate("audit_bundle", audit, ["audit"]) + "\n" +
                   encapsulate("document_issue_manager", manager, ["discover", "check_path", "select_root"]),
        "read_audit": """def read_audit(repo):
    report, valid = audit(repo.resolve(), None, details=True)
    return report if valid else None
""",
        "read_review": """def read_review(root):
    documents = select_root(root)
    issues = documents / "issues"
    check_path(issues / "_candidates", documents)
    return discover(documents, issues, ["planning"])
""",
        "read_template": f"def read_template():\n    return {template!r}\n",
    })


def validate_script(data, name):
    tree = ast.parse(data, filename=name)
    for node in ast.walk(tree):
        if (isinstance(node, ast.Attribute) and node.attr == "path"
                and isinstance(node.value, ast.Name) and node.value.id == "sys"):
            raise ValueError("standalone scripts cannot depend on sys.path")
        if isinstance(node, ast.ImportFrom):
            modules = [node.module] if not node.level else [None]
        elif isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        else:
            continue
        if any(not m or m.split(".")[0] not in sys.stdlib_module_names for m in modules):
            raise ValueError("unresolved standalone dependency")
    compile(tree, name, "exec", dont_inherit=True)


def build(packages):
    """Keep originals intact for transitive imports and validate before installation."""
    try:
        if PUBLISH in packages:
            packages[PUBLISH]["scripts/generate_dashboard.py"] = dashboard(packages).encode()
        for files in packages.values():
            sources = files.copy()
            for module in DEPENDENCIES:
                path = f"scripts/{module}.py"
                if path in sources:
                    files[path] = assemble(sources, module).encode()
            for path, data in files.items():
                if path.endswith(".py"):
                    validate_script(data, path)
    except (KeyError, SyntaxError, tokenize.TokenError, RecursionError) as exc:
        raise ValueError("cannot assemble standalone scripts") from exc
