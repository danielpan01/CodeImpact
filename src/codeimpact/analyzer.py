"""Bounded AST indexing, conservative call resolution and reverse graph traversal.

Edge direction: caller/dependent -> callee/dependency. Impact flows in reverse.
No analyzed code is imported, compiled, installed or executed.
"""

import ast
import hashlib
import json
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from functools import partial
from pathlib import PurePosixPath
from typing import Literal

from codeimpact.additive_exports import AdditiveExports
from codeimpact.arguments import ArgumentFallback
from codeimpact.cached_registration import fixture_getter_paths, registration_exclusions
from codeimpact.call_arguments import CallArgumentFilter, CallBinding
from codeimpact.comparison_helper import add_comparison_helper_edges
from codeimpact.construction_members import construction_reads
from codeimpact.consumed_generators import consumed_paths, guarded_edit
from codeimpact.descriptor_binding import DescriptorFallback
from codeimpact.descriptor_fixtures import fixture_repr_paths
from codeimpact.discovery import (
    CURRENT_POLICY,
    DiscoveryPolicy,
    is_test_file,
    mixed_case_methods,
    shadows_unittest,
)
from codeimpact.dispatch_fallback import DispatchFallback
from codeimpact.eager_sql import eager_paths
from codeimpact.equality import EqualityMode, add_comparison_edges, add_keyed_extrema_edges
from codeimpact.explicit_reexports import add_reexport_edges
from codeimpact.export_equality import export_reads
from codeimpact.export_loop import loop_reads
from codeimpact.export_membership import membership_reads
from codeimpact.filename_dispatch import PRODUCTION as FILENAME_MODULE
from codeimpact.filename_dispatch import filename_exclusions
from codeimpact.fixture_instances import index_fixture_instances
from codeimpact.fixture_receivers import index_fixture_reads
from codeimpact.fixture_streams import index_stream_fixtures, quote_arm_changed
from codeimpact.format_directives import FormatDirectiveFallback, FormatDirectiveMode
from codeimpact.fresh_methods import index_fresh_methods
from codeimpact.guarded_writes import guarded_write_exclusions
from codeimpact.import_provenance import VendorTrees
from codeimpact.inherited_members import inherited_reads
from codeimpact.inner_generator import decision_changed, inner_paths
from codeimpact.lexer_rule import isolated_rule_edit, rule_dependencies
from codeimpact.local_class_members import local_class_reads
from codeimpact.local_receivers import index_local_receivers
from codeimpact.mapping_write import mapping_write_bypasses
from codeimpact.middle_tokens import MiddleTokenFilter
from codeimpact.models import (
    AnalysisRequest,
    DependencyEvidence,
    Edge,
    EdgeKind,
    Recommendation,
    Report,
    Snapshot,
    SourceFile,
    SourceLocation,
    SourceRange,
    SourceRevision,
    Symbol,
    SymbolChange,
)
from codeimpact.module_data import ModuleDataFallback
from codeimpact.module_fixtures import index_module_fixture_calls
from codeimpact.namespace_callback import add_namespace_callback_edges
from codeimpact.outer_generator import outer_paths, reached_edit
from codeimpact.package_methods import index_package_methods
from codeimpact.parameter_rows import ParameterRows
from codeimpact.partial_bindings import PartialBindings
from codeimpact.pytest_registration import PytestRegistration
from codeimpact.regex_initializer import RegexInitializerFallback
from codeimpact.runtime_imports import add_runtime_import_edges
from codeimpact.selection import AggregateFallback, propagation_changes
from codeimpact.setup_properties import setup_property_reads
from codeimpact.split_registration import isolated_addition
from codeimpact.token_cli import closed_cli_test
from codeimpact.token_curly_escape import closed_curly_escape
from codeimpact.token_operations import TokenizerOperationsFallback
from codeimpact.token_pipelines import closed_token_pipeline
from codeimpact.usecwd_fallback import UsecwdFallback
from codeimpact.variadic_fallback import VariadicFallback
from codeimpact.warning_callback import add_warning_callback_edges
from codeimpact.xml_declaration import XMLDeclarationMode

DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def digest(node: ast.AST) -> str:
    return hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()


def module_name(path: str) -> str:
    parts = list(PurePosixPath(path).with_suffix("").parts)
    if parts[0] == "src":
        parts.pop(0)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def dotted(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = dotted(node.value)
        return f"{parent}.{node.attr}" if parent else None
    return None


def import_targets(
    node: ast.Import | ast.ImportFrom, path: str, modules: dict[str, str]
) -> tuple[list[tuple[str, str]], list[str]]:
    """Decode syntax only; returned targets never trigger a Python import."""
    if isinstance(node, ast.Import):
        return (
            [
                (
                    alias.asname or alias.name.split(".")[0],
                    alias.name if alias.asname else alias.name.split(".")[0],
                )
                for alias in node.names
            ],
            [alias.name for alias in node.names],
        )
    mod = module_name(path)
    parent = mod.split(".") if path.endswith("__init__.py") else mod.split(".")[:-1]
    base = node.module or ""
    if node.level:
        base = ".".join(parent[: len(parent) - node.level + 1] + ([base] if base else []))
    bindings = [
        (alias.asname or alias.name, f"{base}.{alias.name}".lstrip("."))
        for alias in node.names
        if alias.name != "*"
    ]
    imported = [
        base,
        *(
            f"{base}.{a.name}"
            for a in node.names
            if a.name != "*" and f"{base}.{a.name}" in modules
        ),
    ]
    return bindings, imported


def ambiguous_module_imports(tree: ast.Module) -> set[str]:
    """Suppress import names with competing module-scope bindings.

    This is flow-insensitive, not execution-order analysis: require exactly one
    direct import and no competing binding anywhere in the module's own scope.
    Function/class/lambda bodies and comprehension targets have separate scopes.
    """
    imported: dict[str, int] = defaultdict(int)
    rebound: set[str] = set()
    direct = set(tree.body)
    wildcard = False

    def scan(node: ast.AST) -> None:
        nonlocal wildcard
        if isinstance(node, DEFINITIONS):
            rebound.add(node.name)
            # Headers execute outside the body: defaults, decorators, bases and
            # annotations may contain assignments in the enclosing scope.
            for field_name, value in ast.iter_fields(node):
                if field_name == "body":
                    continue
                if isinstance(value, ast.AST):
                    scan(value)
                elif isinstance(value, list):
                    for child in value:
                        if isinstance(child, ast.AST):
                            scan(child)
            return
        if isinstance(node, ast.Lambda):
            scan(node.args)
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if alias.name == "*":
                    wildcard = True
                    continue
                binding = alias.asname or (
                    alias.name.split(".")[0] if isinstance(node, ast.Import) else alias.name
                )
                imported[binding] += 1
                if node not in direct:
                    rebound.add(binding)
            return
        if isinstance(node, ast.AnnAssign) and node.value is None:
            # `name: Type` does not assign to name at module scope.
            scan(node.annotation)
            if not isinstance(node.target, ast.Name):
                scan(node.target)
            return
        if isinstance(node, ast.comprehension):
            # Iteration targets do not leak; named expressions in the iter/ifs
            # or result expression can bind in the enclosing scope.
            scan(node.iter)
            for condition in node.ifs:
                scan(condition)
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            # Attribute/subscript stores leave their root Name in Load context.
            rebound.add(node.id)
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and node.name:
            rebound.add(node.name)
        elif isinstance(node, ast.MatchMapping) and node.rest:
            rebound.add(node.rest)
        for child in ast.iter_child_nodes(node):
            scan(child)

    scan(tree)
    return {name for name, count in imported.items() if count != 1 or name in rebound or wildcard}


@dataclass
class LocalImports:
    # bound includes unsupported imports, so they cannot fall through to globals.
    bound: set[str] = field(default_factory=set)
    aliases: dict[str, tuple[str, ast.Import | ast.ImportFrom]] = field(default_factory=dict)
    imports: list[tuple[str, ast.Import | ast.ImportFrom]] = field(default_factory=list)
    wildcard: bool = False


def local_imports(node: ast.AST, path: str, modules: dict[str, str]) -> LocalImports:
    """Recognize one direct, unambiguous binding per name within a function.

    Rebinding is deliberately flow-insensitive: any competing binding suppresses
    that alias throughout this scope. Closures and branch-dependent imports are
    not resolved. Nested functions are indexed separately.
    """
    result = LocalImports()
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return result
    args = node.args
    blocked = {a.arg for a in [*args.posonlyargs, *args.args, *args.kwonlyargs]}
    blocked.update(a.arg for a in (args.vararg, args.kwarg) if a)
    candidates: dict[str, list[tuple[str, ast.Import | ast.ImportFrom]]] = defaultdict(list)
    direct = set(node.body)

    def mutation_root(current: ast.AST) -> str | None:
        while isinstance(current, (ast.Attribute, ast.Subscript)):
            current = current.value
        return current.id if isinstance(current, ast.Name) else None

    def scan(current: ast.AST) -> None:
        if isinstance(current, DEFINITIONS):
            blocked.add(current.name)
            # Defaults/decorators/bases execute in this enclosing scope. Do not
            # confuse their stores with ordinary assignments in the nested body.
            for field_name, value in ast.iter_fields(current):
                if field_name == "body":
                    continue
                if isinstance(value, ast.AST):
                    scan(value)
                elif isinstance(value, list):
                    for child in value:
                        if isinstance(child, ast.AST):
                            scan(child)
            # An inner nonlocal declaration or attribute mutation can invalidate
            # the outer alias. Ordinary inner name assignments cannot.
            for child in ast.walk(current):
                if isinstance(child, ast.Nonlocal):
                    blocked.update(child.names)
                elif isinstance(child, (ast.Attribute, ast.Subscript)) and isinstance(
                    child.ctx, (ast.Store, ast.Del)
                ):
                    if root := mutation_root(child):
                        blocked.add(root)
            return
        if isinstance(current, ast.Lambda):
            # Lambda defaults also run now; the lambda body has its own bindings.
            scan(current.args)
            return
        if isinstance(current, (ast.Import, ast.ImportFrom)):
            bindings, imported = import_targets(current, path, modules)
            parent = module_name(path).split(".")
            if not path.endswith("__init__.py"):
                parent = parent[:-1]
            valid_relative = not isinstance(current, ast.ImportFrom) or current.level <= len(parent)
            eligible = current in direct and valid_relative
            for binding, target in bindings:
                result.bound.add(binding)
                candidates[binding].append((target, current))
                if not eligible:
                    blocked.add(binding)
            result.wildcard |= any(alias.name == "*" for alias in current.names)
            if eligible:
                result.imports.extend((target, current) for target in imported)
            return
        if isinstance(current, ast.Name) and isinstance(current.ctx, (ast.Store, ast.Del)):
            blocked.add(current.id)
        elif isinstance(current, (ast.Attribute, ast.Subscript)) and isinstance(
            current.ctx, (ast.Store, ast.Del)
        ):
            if root := mutation_root(current):
                blocked.add(root)
        elif isinstance(current, (ast.Global, ast.Nonlocal)):
            blocked.update(current.names)
        elif isinstance(current, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and current.name:
            blocked.add(current.name)
        elif isinstance(current, ast.MatchMapping) and current.rest:
            blocked.add(current.rest)
        for child in ast.iter_child_nodes(current):
            scan(child)

    for statement in node.body:
        scan(statement)
    result.aliases = {
        binding: values[0]
        for binding, values in candidates.items()
        if len(values) == 1 and binding not in blocked and not result.wildcard
    }
    return result


@dataclass
class IndexedEdge:
    source: str
    target: str
    kind: EdgeKind
    evidence: list[DependencyEvidence] = field(default_factory=list)
    evidence_keys: set[tuple[int, int, str]] = field(default_factory=set)


@dataclass
class Index:
    call_bindings: dict[ast.Call, CallBinding] = field(default_factory=dict)
    partials: PartialBindings | None = None
    nodes: dict[str, Symbol] = field(default_factory=dict)
    edges: dict[tuple[str, str, str], IndexedEdge] = field(default_factory=dict)
    ranges: dict[str, SourceRange] = field(default_factory=dict)
    sources: dict[str, SourceRevision] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    # Internal source data for bounded selection; never serialized or executed.
    syntax: dict[str, ast.AST] = field(default_factory=dict)
    aliases: dict[str, dict[str, str]] = field(default_factory=dict)
    ambiguous: dict[str, set[str]] = field(default_factory=dict)
    local_bindings: dict[str, LocalImports] = field(default_factory=dict)

    def add_edge(
        self,
        source: str,
        target: str,
        kind: EdgeKind,
        evidence: str,
        location: SourceLocation,
    ) -> None:
        if target in self.nodes and source != target:
            edge = self.edges.setdefault((source, target, kind), IndexedEdge(source, target, kind))
            key = (location.line, location.end_line, evidence)
            if key in edge.evidence_keys:
                return
            edge.evidence_keys.add(key)
            item = DependencyEvidence(
                text=evidence,
                location=location,
                target_location=SourceLocation(
                    path=self.nodes[target].path, **self.ranges[target].model_dump()
                ),
            )
            edge.evidence.append(item)


def build_index(
    snapshot: Snapshot,
    *,
    policy: DiscoveryPolicy = CURRENT_POLICY,
    reexports: bool = True,
    fixtures: bool = True,
    runtime_imports: bool = True,
    equality: EqualityMode = True,
    fresh_methods: bool = True,
) -> Index:
    index = Index()
    trees: dict[str, ast.Module] = {}
    modules: dict[str, str] = {}
    names: dict[str, str] = {}
    definitions: dict[str, list[tuple[str, ast.AST, str]]] = defaultdict(list)
    source_lines: dict[str, list[str]] = {}

    expand = policy == CURRENT_POLICY and not shadows_unittest(snapshot.files)

    def collect(
        path: str,
        nodes: list[ast.stmt],
        test_file: bool,
        mixed: set[ast.FunctionDef],
        prefix: str = "",
    ) -> None:
        for node in nodes:
            if isinstance(node, DEFINITIONS):
                name = f"{prefix}.{node.name}" if prefix else node.name
                sid = f"{path}::{name}"
                index.syntax[sid] = node
                is_test = (
                    test_file
                    and (node.name.startswith("test_") or node in mixed)
                    and not isinstance(node, ast.ClassDef)
                )
                kind: Literal["test", "class", "function"] = (
                    "test" if is_test else "class" if isinstance(node, ast.ClassDef) else "function"
                )
                index.nodes[sid] = Symbol(
                    id=sid,
                    name=name,
                    path=path,
                    line=node.lineno,
                    end_line=node.end_lineno or node.lineno,
                    kind=kind,
                    fingerprint=digest(node),
                )
                start = min([node.lineno, *(d.lineno for d in node.decorator_list)])
                # AST decorator expressions omit the @ token and wrapping parentheses.
                # Walk back through that prefix to retain the complete first decorator.
                if node.decorator_list:
                    while start > 1 and not source_lines[path][start - 1].lstrip().startswith("@"):
                        start -= 1
                index.ranges[sid] = SourceRange(
                    line=start,
                    end_line=node.end_lineno or node.lineno,
                )
                names[f"{module_name(path)}.{name}"] = sid
                definitions[path].append((sid, node, name))
                collect(path, node.body, test_file, mixed, name)

    for path, source in sorted(snapshot.files.items()):
        # Match Python's universal physical newlines, not str.splitlines()'s extra
        # Unicode separators (which can occur inside a string on a single code line).
        lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        if lines[-1] == "":
            lines.pop()
        source_lines[path] = lines
        parse_status: Literal["parsed", "unparseable"] = "parsed"
        try:
            tree = ast.parse(source, filename=path)
        except (SyntaxError, ValueError, RecursionError) as exc:
            index.warnings.append(f"Cannot parse {path}: {type(exc).__name__}")
            # Keep failed modules in the graph and distinguish invalid source revisions.
            tree = ast.Module(body=[], type_ignores=[])
            fingerprint = hashlib.sha256(source.encode()).hexdigest()
            parse_status = "unparseable"
        else:
            # Successful parses use AST semantics, even for empty/comment-only modules.
            fingerprint = digest(tree)
        index.sources[path] = SourceRevision(text=source, parse_status=parse_status)
        trees[path] = tree
        mod = module_name(path)
        if mod in modules:
            raise ValueError(f"Ambiguous module layout: {path} and {modules[mod]}")
        modules[mod] = path
        sid = f"{path}::<module>"
        index.syntax[sid] = tree
        # Module fingerprints include all source semantics. Module dependency edges are
        # conservative fallbacks; the UI labels them separately from resolved calls.
        index.nodes[sid] = Symbol(
            id=sid,
            name=mod or "<root>",
            path=path,
            line=1,
            end_line=max(1, len(lines)),
            kind="module",
            fingerprint=fingerprint,
        )
        index.ranges[sid] = SourceRange(line=1, end_line=index.nodes[sid].end_line)
        names[mod] = sid
        test_file = is_test_file(path, policy=policy)
        mixed = mixed_case_methods(tree) if expand and test_file else set()
        collect(path, tree.body, test_file, mixed)

    partials = PartialBindings(trees, modules, import_targets)
    index.partials = partials
    runtime_calls = add_runtime_import_edges(index) if runtime_imports else set()
    for path, tree in trees.items():
        mod = module_name(path)
        module_id = f"{path}::<module>"
        aliases: dict[str, str] = {}
        imports: list[tuple[str, ast.Import | ast.ImportFrom]] = []
        # Retain conservative direct-import edges even when a name is rebound.
        # Only precise calls are suppressed by the module binding audit below.
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                bindings, imported_modules = import_targets(node, path, modules)
                aliases.update(bindings)
                imports.extend((target, node) for target in imported_modules)
                for alias in node.names:
                    if alias.name == "*":
                        index.warnings.append(
                            f"Wildcard import is unresolved: {path}:{node.lineno}"
                        )
        for imported, statement in imports:
            if imported in modules:
                target = f"{modules[imported]}::<module>"
                index.add_edge(
                    module_id,
                    target,
                    "import",
                    f"{path}:{statement.lineno} imports {imported}",
                    SourceLocation(
                        path=path,
                        line=statement.lineno,
                        end_line=statement.end_lineno or statement.lineno,
                    ),
                )

        ambiguous = ambiguous_module_imports(tree)
        index.aliases[path] = aliases
        index.ambiguous[path] = ambiguous
        if ambiguous:
            index.warnings.append(
                f"Ambiguous module import binding: {module_id}: {', '.join(sorted(ambiguous))}"
            )
        scopes = {
            name: local_imports(definition, path, modules)
            for _, definition, name in definitions[path]
        }
        for sid, definition, name in definitions[path]:
            index.add_edge(
                sid,
                module_id,
                "module",
                "Conservative dependency on module initialization",
                SourceLocation(path=path, **index.ranges[sid].model_dump()),
            )
            local = scopes[name]
            index.local_bindings[sid] = local
            for imported, statement in local.imports:
                if imported in modules:
                    index.add_edge(
                        sid,
                        f"{modules[imported]}::<module>",
                        "import",
                        f"{path}:{statement.lineno} imports {imported}",
                        SourceLocation(
                            path=path,
                            line=statement.lineno,
                            end_line=statement.end_lineno or statement.lineno,
                        ),
                    )
            if local.wildcard:
                index.warnings.append(f"Wildcard local import is unresolved: {sid}")
            if unresolved := local.bound - local.aliases.keys():
                index.warnings.append(
                    f"Ambiguous or unsupported local import binding: {sid}: "
                    f"{', '.join(sorted(unresolved))}"
                )
            parents = name.split(".")[:-1]
            enclosing = set().union(
                *(
                    scopes[".".join(parents[:i])].bound
                    for i in range(1, len(parents) + 1)
                    if ".".join(parents[:i]) in scopes
                )
            )
            connect_calls(
                index,
                definition,
                sid,
                name,
                path,
                mod,
                aliases,
                names,
                local,
                enclosing,
                ambiguous,
                partials,
                [
                    other
                    for _, other, qualified in definitions[path]
                    if name == qualified or name.startswith(qualified + ".")
                ],
                runtime_calls,
            )
    if fresh_methods:
        index_fresh_methods(index)
        index_local_receivers(index)
        index_package_methods(index)
        inherited_reads(index)
        construction_reads(index)
        local_class_reads(index)
        setup_property_reads(index)
        export_reads(index)
        loop_reads(index)
        if fixtures:
            membership_reads(index)
            index_module_fixture_calls(index)
            index_fixture_instances(index)
        consumed_paths(index)
        streams = inner_paths(index, outer_paths(index))
        eager_paths(index, streams, rule_dependencies(index, streams))
    if reexports:
        add_reexport_edges(index)
    if fixtures:
        index_fixture_reads(index)
        index_stream_fixtures(index)
    if equality:
        add_comparison_edges(index, mode=equality)
    if equality in (
        True,
        "comparison-helper",
        "dictionary-comparison-helper",
        "namespace-callback",
        "parameter-replace-equality",
        "parameter-dictionary-equality",
        "keyed-parameters",
        "keyed-extrema",
    ):
        add_keyed_extrema_edges(index, literal_tables=equality != "keyed-extrema")
    if equality in (
        True,
        "comparison-helper",
        "dictionary-comparison-helper",
        "namespace-callback",
    ):
        add_comparison_helper_edges(index, allow_dictionary=equality != "comparison-helper")
    if equality in (True, "namespace-callback"):
        add_namespace_callback_edges(index)
    if equality is True:
        add_warning_callback_edges(index)
    return index


def connect_calls(
    index: Index,
    node: ast.AST,
    sid: str,
    name: str,
    path: str,
    mod: str,
    aliases: dict[str, str],
    names: dict[str, str],
    local: LocalImports,
    enclosing_imports: set[str],
    ambiguous_imports: set[str],
    partials: PartialBindings,
    partial_scopes: list[ast.AST],
    runtime_calls: set[ast.Call],
) -> None:
    args = getattr(node, "args", None)
    shadowed = {a.arg for a in (args.posonlyargs + args.args + args.kwonlyargs)} if args else set()
    if args:
        shadowed.update(a.arg for a in (args.vararg, args.kwarg) if a)

    def visit(
        current: ast.AST, allow_local: bool = True, partial_shadowed: frozenset[str] = frozenset()
    ) -> None:
        if current is not node and isinstance(current, DEFINITIONS):
            return
        if isinstance(
            current, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
        ):
            allow_local = False
            # A global partial can be used in a comprehension/lambda only when
            # the inner scope does not shadow it. Local imports retain their
            # existing more conservative handling.
            partial_shadowed = (
                partial_shadowed
                | frozenset(
                    child.id
                    for child in ast.walk(current)
                    if isinstance(child, ast.Name) and isinstance(child.ctx, (ast.Store, ast.Del))
                )
                | frozenset(child.arg for child in ast.walk(current) if isinstance(child, ast.arg))
            )
        if isinstance(current, ast.Call) and current not in runtime_calls:
            call = dotted(current.func)
            target: str | None = None
            if call:
                root, _, tail = call.partition(".")
                handled, partial_target, detail = partials.call_target(
                    path, call, current, partial_scopes, root not in partial_shadowed
                )
                if local.wildcard:
                    pass
                elif root in local.bound:
                    binding = local.aliases.get(root)
                    if allow_local and binding:
                        target_name, statement = binding
                        # Source positions include columns for imports/calls on one line.
                        if (current.lineno, current.col_offset) > (
                            statement.end_lineno or statement.lineno,
                            statement.end_col_offset or 0,
                        ):
                            target = names.get(target_name + (f".{tail}" if tail else ""))
                elif handled:
                    target = partial_target
                elif root in shadowed or root in enclosing_imports or root in ambiguous_imports:
                    pass
                elif root in aliases:
                    target = names.get(aliases[root] + (f".{tail}" if tail else ""))
                else:
                    scope = name.split(".")
                    # Resolve nested lexical functions, then module-level functions.
                    while target is None:
                        target = names.get(".".join([mod, *scope, call]))
                        if not scope:
                            break
                        scope.pop()
                if target:
                    call_binding = CallBinding(sid, target)
                    if partial_target:
                        construction = partials.candidates[path][call].value
                        assert isinstance(construction, ast.Call)
                        call_binding = CallBinding(
                            sid,
                            target,
                            tuple(construction.args[1:]),
                            tuple(construction.keywords),
                            call,
                        )
                    index.call_bindings[current] = call_binding
                    index.add_edge(
                        sid,
                        target,
                        "call",
                        f"{path}:{current.lineno} calls {call}{detail if partial_target else ''}",
                        SourceLocation(
                            path=path,
                            line=current.lineno,
                            end_line=current.end_lineno or current.lineno,
                        ),
                    )
                elif call not in {
                    "len",
                    "str",
                    "int",
                    "float",
                    "bool",
                    "list",
                    "dict",
                    "set",
                    "range",
                    "print",
                    "min",
                    "max",
                    "sum",
                    "round",
                    "abs",
                }:
                    index.warnings.append(f"Unresolved call {call}: {path}:{current.lineno}")
            else:
                index.warnings.append(f"Dynamic call: {path}:{current.lineno}")
        for child in ast.iter_child_nodes(current):
            visit(child, allow_local, partial_shadowed)

    # Assignments can rebind a global/imported callable. Avoid claiming a
    # precise edge in this case (module fallback can still select tests).
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Store):
            shadowed.add(child.id)
    visit(node)


def merge_edges(before: Index, after: Index) -> dict[tuple[str, str, str], Edge]:
    result = {}
    for key in sorted(before.edges.keys() | after.edges.keys()):
        old, new = before.edges.get(key), after.edges.get(key)
        edge = new or old
        assert edge is not None
        result[key] = Edge(
            id=hashlib.sha256(json.dumps(key, ensure_ascii=True).encode()).hexdigest(),
            source=edge.source,
            target=edge.target,
            kind=edge.kind,
            revision="both" if old and new else "before" if old else "after",
            before=sorted(
                old.evidence, key=lambda e: (e.location.line, e.location.end_line, e.text)
            )
            if old
            else [],
            after=sorted(new.evidence, key=lambda e: (e.location.line, e.location.end_line, e.text))
            if new
            else [],
        )
    return result


def analyze(
    request: AnalysisRequest,
    *,
    policy: DiscoveryPolicy = CURRENT_POLICY,
    variadic: bool = True,
    parameter_rows: bool = True,
    reexports: bool = True,
    fixtures: bool = True,
    runtime_imports: bool = True,
    equality: EqualityMode = True,
    xml_declaration: XMLDeclarationMode = "postprocessor",
    usecwd: bool = True,
    middle_tokens: bool = True,
    pytest_registration: bool = True,
    regex_initializer: bool = True,
    token_operations: bool = True,
    regex_helpers: bool = True,
    token_pipelines: bool = True,
    token_string_parts: bool = True,
    token_adjacent_strings: bool = True,
    token_versioned_fstrings: bool = True,
    token_cli: bool = True,
    token_curly_escape: bool = True,
    format_directives: FormatDirectiveMode = "guarded-writes",
    vendor_trees: VendorTrees = (None, None),
) -> Report:
    started = time.perf_counter()
    before = build_index(
        request.base,
        policy=policy,
        reexports=False,
        fixtures=False,
        runtime_imports=runtime_imports,
        equality=False,
        fresh_methods=False,
    )
    after = build_index(
        request.head,
        policy=policy,
        reexports=False,
        fixtures=False,
        runtime_imports=runtime_imports,
        equality=False,
        fresh_methods=False,
    )
    nodes = before.nodes | after.nodes
    edges = merge_edges(before, after)
    changed = sorted(
        sid
        for sid in nodes
        if (
            sid not in before.nodes
            or sid not in after.nodes
            or before.nodes[sid].fingerprint != after.nodes[sid].fingerprint
        )
    )
    reverse: dict[str, set[str]] = defaultdict(set)
    typed_pairs: dict[tuple[str, str], list[Edge]] = defaultdict(list)
    for edge in edges.values():
        reverse[edge.target].add(edge.source)
        typed_pairs[(edge.source, edge.target)].append(edge)

    # A second traversal over call edges supplies stronger evidence when available.
    active = propagation_changes(before, after, changed)
    mapping_bypasses = mapping_write_bypasses(before, after, active)
    mapping_aggregates = {
        f"{nodes[target].path}::<module>": tests for target, tests in mapping_bypasses.items()
    }
    arguments = ArgumentFallback(before, after, {nodes[sid].path for sid in active})
    active = [sid for sid in active if sid not in arguments.passive_import_modules]
    aggregate = [sid for sid in changed if nodes[sid].kind == "module" and sid not in active]
    aggregate_paths = {nodes[sid].path for sid in aggregate}
    filename_only = filename_exclusions(before, after, aggregate_paths, vendor_trees)
    fallback = AggregateFallback(before, after, aggregate_paths)
    descriptors = DescriptorFallback(fallback.before, fallback.after, aggregate_paths)
    call_arguments = CallArgumentFilter(
        before, after, {nodes[sid].path for sid in active}, xml_declaration=xml_declaration
    )

    dispatch = DispatchFallback(before, after, call_arguments)
    usecwd_fallback = UsecwdFallback(before, after, aggregate_paths) if usecwd else None
    module_data = ModuleDataFallback(before, after, {nodes[sid].path for sid in active})
    exports = AdditiveExports(before, after, {nodes[sid].path for sid in active})
    rows = ParameterRows(
        before, after, {nodes[sid].path for sid in active} if parameter_rows else set()
    )
    guarded = VariadicFallback(
        fallback.before,
        fallback.after,
        {nodes[sid].path for sid in changed if nodes[sid].kind == "module"} if variadic else set(),
    )

    pipeline_proof = (
        partial(
            closed_token_pipeline,
            token_string_parts=token_string_parts,
            token_adjacent_strings=token_adjacent_strings,
            token_versioned_fstrings=token_versioned_fstrings,
        )
        if token_pipelines
        else None
    )
    middle = (
        MiddleTokenFilter(
            before, after, active, pipeline_proof, closed_cli_test if token_cli else None
        )
        if middle_tokens
        else None
    )
    registration = (
        PytestRegistration(
            middle,
            {nodes[sid].path for sid in changed if nodes[sid].kind == "module"},
            call_arguments.changes,
            closed_curly_escape if token_curly_escape else None,
        )
        if middle is not None and pytest_registration
        else None
    )
    regex_fallback = (
        RegexInitializerFallback(registration)
        if registration is not None and regex_initializer
        else None
    )
    operation_fallback = (
        TokenizerOperationsFallback(
            registration,
            regex_fallback,
            token_operations=token_operations,
            regex_helpers=regex_helpers,
        )
        if registration is not None and (token_operations or regex_helpers)
        else None
    )
    cached_registrations = registration_exclusions(before, after)
    registration_modules = set(cached_registrations.values())
    changed_ids = set(changed)
    changed_modules = {nodes[sid].path for sid in changed if nodes[sid].kind == "module"}
    isolated_registrations = {
        path
        for path in changed_modules
        if pytest_registration and isolated_addition(before, after, path)
    }
    write_exclusions = (
        guarded_write_exclusions(before, after, changed_modules)
        if format_directives == "guarded-writes"
        else {}
    )
    write_paths = {path for paths_for_test in write_exclusions.values() for path in paths_for_test}
    directives = (
        FormatDirectiveFallback(
            before,
            after,
            changed_modules,
            "hyphenated-alignment" if format_directives == "guarded-writes" else format_directives,
        )
        if format_directives
        else None
    )

    def directive_excludes(sid: str, path: str) -> bool:
        return directives is not None and directives.excludes(sid, path)

    def operation_excludes(sid: str, path: str) -> bool:
        return (
            operation_fallback is not None
            and sid not in changed_ids
            and operation_fallback.excludes(sid, path)
        )

    def registration_excludes(sid: str, path: str) -> bool:
        return sid not in changed_ids and (
            (path in isolated_registrations and nodes[sid].path == path)
            or (registration is not None and registration.excludes(sid, path))
        )

    def middle_excludes(sid: str, target: str, seed: str) -> bool:
        return (
            middle is not None
            and sid not in changed_ids
            and nodes[sid].kind == "test"
            and middle.excludes(sid, target, seed)
        )

    def walk(
        seeds: list[str],
        calls_only: bool,
        aggregate_path: str | None = None,
        initialization_path: str | None = None,
        body_path: str | None = None,
        revision: Literal["before", "after"] | None = None,
        middle_seed: str | None = None,
    ) -> dict[str, list[str]]:
        adjacency: dict[str, set[str]] = defaultdict(set)
        for edge in edges.values():
            if revision is not None and not getattr(edge, revision):
                continue
            if not calls_only or edge.kind == "call":
                if (
                    middle_seed is not None
                    and edge.kind == "call"
                    and middle_excludes(edge.source, edge.target, middle_seed)
                ):
                    continue
                if (
                    body_path is not None
                    and edge.kind == "call"
                    and nodes[edge.source].kind == "test"
                    and edge.source not in changed
                    and not call_arguments.allows(edge.source, edge.target, body_path)
                ):
                    continue
                if (
                    initialization_path is not None
                    and nodes[edge.source].kind == "test"
                    and not arguments.allows(edge.source, initialization_path)
                ):
                    continue
                if (
                    aggregate_path is not None
                    and (
                        edge.kind == "module"
                        or (edge.kind == "import" and nodes[edge.source].kind != "module")
                    )
                    and not fallback.allows(edge.source, aggregate_path)
                ):
                    continue
                adjacency[edge.target].add(edge.source)
        paths = {sid: [sid] for sid in seeds}
        queue = deque(seeds)
        while queue:
            dependency = queue.popleft()
            for dependent in sorted(adjacency[dependency]):
                if dependent not in paths:
                    paths[dependent] = [dependent, *paths[dependency]]
                    queue.append(dependent)
        return paths

    def reachable_paths(
        seeds: list[str], calls_only: bool, *, body_path: str | None = None
    ) -> dict[str, list[str]]:
        def module_filter(seed: str) -> bool:
            return (
                body_path is None
                and nodes[seed].kind == "module"
                and (
                    nodes[seed].path in guarded.changes
                    or nodes[seed].path in rows.changes
                    or registration is not None
                    and nodes[seed].path in registration.test_modules
                    or regex_fallback is not None
                    and nodes[seed].path in regex_fallback.production_paths
                    or nodes[seed].path in registration_modules
                    or nodes[seed].path in isolated_registrations
                    or nodes[seed].path in write_paths
                    or directives is not None
                    and nodes[seed].path in directives.paths
                )
            )

        def module_allows(sid: str, seed: str) -> bool:
            path = nodes[seed].path
            return not module_filter(seed) or (
                guarded.allows(sid, path)
                and rows.allows(sid, path)
                and not registration_excludes(sid, path)
                and not operation_excludes(sid, path)
                and cached_registrations.get(sid) != path
                and path not in write_exclusions.get(sid, ())
                and not directive_excludes(sid, path)
                and (
                    regex_fallback is None
                    or sid in changed_ids
                    or not regex_fallback.excludes(sid, path)
                )
            )

        result = walk(seeds, calls_only, body_path=body_path)
        filtered_seeds = {
            seed
            for seed in seeds
            if seed in mapping_bypasses
            or module_filter(seed)
            or (middle is not None and seed in middle.routes)
        }
        excluded = {
            sid
            for sid, path in result.items()
            if nodes[sid].kind == "test"
            and path[-1] in filtered_seeds
            and (
                sid in mapping_bypasses.get(path[-1], ())
                or not module_allows(sid, path[-1])
                or (len(path) > 1 and middle_excludes(sid, path[1], path[-1]))
            )
        }
        if not excluded:
            return result

        # Preserve the original multi-source ordering for all other tests.
        alternate = walk(
            [seed for seed in seeds if seed not in filtered_seeds],
            calls_only,
            body_path=body_path,
        )
        for sid in excluded:
            result.pop(sid)
            if sid in alternate:
                result[sid] = alternate[sid]
        for seed in sorted(filtered_seeds):
            candidates = walk([seed], calls_only, body_path=body_path, middle_seed=seed)
            for sid in sorted(excluded & candidates.keys()):
                candidate, current = candidates[sid], result.get(sid)
                if (
                    sid not in mapping_bypasses.get(seed, ())
                    and module_allows(sid, seed)
                    and (current is None or (len(candidate), candidate) < (len(current), current))
                ):
                    result[sid] = candidate
        return result

    def active_paths(calls_only: bool) -> dict[str, list[str]]:
        seeds = [sid for sid in active if not calls_only or nodes[sid].kind != "module"]
        ordinary = [
            sid
            for sid in seeds
            if nodes[sid].path not in arguments.changes
            and nodes[sid].path not in call_arguments.changes
            and nodes[sid].path not in module_data.changes
            and not (nodes[sid].kind == "module" and nodes[sid].path in exports.changes)
        ]
        result = reachable_paths(ordinary, calls_only)
        for source_path in call_arguments.changes:
            group = [sid for sid in seeds if nodes[sid].path == source_path]
            for sid, candidate in reachable_paths(group, calls_only, body_path=source_path).items():
                current = result.get(sid)
                if current is None or (len(candidate), candidate) < (len(current), current):
                    result[sid] = candidate
        for source_path in module_data.changes:
            group = [sid for sid in seeds if nodes[sid].path == source_path]
            for sid, candidate in walk(group, calls_only).items():
                if nodes[sid].kind == "test" and not module_data.allows(sid, source_path):
                    continue
                current = result.get(sid)
                if current is None or (len(candidate), candidate) < (len(current), current):
                    result[sid] = candidate
        for source_path in exports.changes:
            seed = f"{source_path}::<module>"
            if seed not in seeds:
                continue
            for sid, candidate in walk([seed], calls_only).items():
                if nodes[sid].kind == "test" and not exports.allows(sid, source_path):
                    continue
                current = result.get(sid)
                if current is None or (len(candidate), candidate) < (len(current), current):
                    result[sid] = candidate
        for source_path in arguments.changes:
            group = [sid for sid in seeds if nodes[sid].path == source_path]
            for sid, candidate in walk(group, calls_only, initialization_path=source_path).items():
                current = result.get(sid)
                if current is None or (len(candidate), candidate) < (len(current), current):
                    result[sid] = candidate
        return result

    paths = active_paths(False)
    for module in aggregate:
        for sid, candidate in walk(
            [module], False, nodes[module].path, body_path=nodes[module].path
        ).items():
            if nodes[sid].kind == "test" and (
                (
                    sid not in changed
                    and (
                        sid in mapping_aggregates.get(module, ())
                        or (sid in filename_only and nodes[module].path == FILENAME_MODULE)
                        or call_arguments.excludes_declaration_fallback(sid, nodes[module].path)
                        or registration_excludes(sid, nodes[module].path)
                        or operation_excludes(sid, nodes[module].path)
                        or nodes[module].path in write_exclusions.get(sid, ())
                        or directive_excludes(sid, nodes[module].path)
                        or usecwd_fallback is not None
                        and usecwd_fallback.excludes(sid, nodes[module].path)
                    )
                )
                or not descriptors.allows(sid, nodes[module].path)
                or not dispatch.allows(sid, nodes[module].path)
                or not guarded.allows(sid, nodes[module].path)
            ):
                continue
            current = paths.get(sid)
            if current is None or (len(candidate), candidate) < (len(current), current):
                paths[sid] = candidate
    call_paths = active_paths(True)
    fixture_paths: dict[str, list[str]] = {}
    old_fixtures, old_reads = index_fixture_reads(before) if fixtures else (set(), {})
    new_fixtures, new_reads = index_fixture_reads(after) if fixtures else (set(), {})
    # A new path must exist in one revision from injection through the call trail.
    # Keep the existing selection and ranking for paths that already have call evidence.
    fixture_seeds = [sid for sid in active if nodes[sid].kind != "module"]
    revision_injections: tuple[
        tuple[Literal["before", "after"], set[tuple[str, str, str]]], ...
    ] = (("before", old_fixtures), ("after", new_fixtures))
    for revision, injections in revision_injections:
        if not injections:
            continue
        revision_calls = walk(fixture_seeds, True, revision=revision)
        for source, target, _ in sorted(injections):
            tail = revision_calls.get(target)
            getter = (old_reads if revision == "before" else new_reads).get(target)
            if tail is None and getter in fixture_seeds:
                tail = [target, getter]
            if tail is None or source in call_paths or source in tail:
                continue
            candidate = [source, *tail]
            current = fixture_paths.get(source)
            if current is None or (len(candidate), candidate) < (len(current), current):
                fixture_paths[source] = candidate
    # These witnesses depend on the actual stream supplied by this local provider.
    # A class node can share the edit fingerprint; keep the proved initializer endpoint.
    if fixtures:
        stream_edits: dict[str, bool] = {}
        for idx, requests in ((before, old_fixtures), (after, new_fixtures)):
            for source, path in index_stream_fixtures(idx).items():
                requests.add((source, path[1], "fixture"))
                target = path[-1]
                if target not in stream_edits:
                    stream_edits[target] = target in fixture_seeds and quote_arm_changed(
                        before, after, target
                    )
                if stream_edits[target] and source not in call_paths:
                    current = fixture_paths.get(source)
                    if current is None or (len(path), path) < (len(current), current):
                        fixture_paths[source] = path
    added_calls: dict[str, str] = {}
    added_incoming: dict[str, set[str]] = defaultdict(set)
    active_targets = set(active)
    if reexports:
        # The existing graph selects tests. New edges can explain those tests
        # without expanding, pruning or rerouting the selection walk.
        additions = add_reexport_edges(before) | add_reexport_edges(after)
        if additions:
            for source, target, _ in sorted(additions):
                added_incoming[target].add(source)
                if (
                    source in paths
                    and nodes[source].kind == "test"
                    and source not in call_paths
                    and target in active_targets
                    and not middle_excludes(source, target, target)
                    and call_arguments.allows(source, target, nodes[target].path)
                ):
                    added_calls.setdefault(source, target)
    comparisons = set()
    if equality:
        # A comparison site directly calls the proved binding. Keep the original
        # walks and scores for all other paths, including direct test edits.
        comparisons = add_comparison_edges(before, mode=equality) | add_comparison_edges(
            after, mode=equality
        )
        for source, target in sorted(comparisons):
            if (
                target in active_targets
                and source not in call_paths
                and source not in fixture_paths
            ):
                added_calls.setdefault(source, target)
                added_incoming[target].add(source)
                paths.setdefault(source, [source, target])
    for source, path in fixture_paths.items():
        paths.setdefault(source, path)
    context_paths: dict[str, list[str]] = {}
    context_incoming: dict[str, set[str]] = defaultdict(set)
    outer_before, outer_after = outer_paths(before), outer_paths(after)
    reached_outer = {
        target
        for _, _, target in outer_before | outer_after
        if target in active_targets and reached_edit(before, after, target)
    }
    old_consumed, new_consumed = consumed_paths(before), consumed_paths(after)
    guarded_targets = {
        target
        for _, _, target in old_consumed | new_consumed
        if target in active_targets and guarded_edit(before, after, target)
    }
    before_trails = {trail for trail in old_consumed if trail[-1] in guarded_targets} | {
        t for t in outer_before if t[-1] in reached_outer
    }
    after_trails = {trail for trail in new_consumed if trail[-1] in guarded_targets} | {
        t for t in outer_after if t[-1] in reached_outer
    }
    if equality in (
        True,
        "comparison-helper",
        "dictionary-comparison-helper",
        "namespace-callback",
        "parameter-replace-equality",
        "parameter-dictionary-equality",
        "keyed-parameters",
        "keyed-extrema",
    ):
        before_trails |= add_keyed_extrema_edges(before, literal_tables=equality != "keyed-extrema")
        after_trails |= add_keyed_extrema_edges(after, literal_tables=equality != "keyed-extrema")
        if equality is True:
            before_trails |= add_warning_callback_edges(before)
            after_trails |= add_warning_callback_edges(after)
    inner_before, inner_after = inner_paths(before, outer_before), inner_paths(after, outer_after)
    # A particular consumer can depend on a module's rule table without
    # making that dependency available to every caller of the lexer.
    old_attempts = rule_dependencies(before, inner_before)
    new_attempts = rule_dependencies(after, inner_after)
    eager_before = eager_paths(before, inner_before, old_attempts)
    eager_after = eager_paths(after, inner_after, new_attempts)
    attempts = old_attempts | new_attempts
    data_incoming: dict[str, set[str]] = defaultdict(set)
    for target in set(attempts.values()) & active_targets:
        if isolated_rule_edit(before, after, target):
            data_incoming[target] = {sid for sid, end in attempts.items() if end == target}
    # Keep data witnesses local to the reader. Only replace the ordinary
    # two-hop fallback through this same import, after proving an export
    # change on the same package in both snapshots. Leave other seeds alone.
    old_lists, new_lists = export_reads(before), export_reads(after)
    old_lists.update(loop_reads(before))
    new_lists.update(loop_reads(after))
    if fixtures:
        old_lists.update(membership_reads(before))
        new_lists.update(membership_reads(after))
    export_targets = {}
    for sid in sorted(old_lists.keys() & new_lists.keys()):
        base_read, head_read = old_lists[sid], new_lists[sid]
        target = head_read.target
        prior_path = paths.get(sid)
        if (
            target in active_targets
            and sid not in changed
            and target == base_read.target
            and base_read.names != head_read.names
            and prior_path
            and len(prior_path) == 3
            and prior_path[1] == f"{nodes[sid].path}::<module>"
            and prior_path[-1] in (head_read.parent, target)
        ):
            export_targets[sid] = target
            data_incoming[target].add(sid)
    decisions = {
        target
        for target in {trail[-1] for trail in inner_before.keys() | inner_after.keys()}
        if target in active_targets and decision_changed(before, after, target)
    }
    before_context: set[tuple[str, ...]] = {
        *before_trails,
        *(t for t in inner_before if t[-1] in decisions),
        *(t for t in eager_before if t[-1] in decisions),
    }
    after_context: set[tuple[str, ...]] = {
        *after_trails,
        *(t for t in inner_after if t[-1] in decisions),
        *(t for t in eager_after if t[-1] in decisions),
    }
    for trail in sorted(before_context | after_context):
        source, target = trail[0], trail[-1]
        context_incoming[target].add(trail[-2])
        if (
            target in active_targets
            and source not in call_paths
            and source not in fixture_paths
            and source not in added_calls
        ):
            # An ordinary caller edge and a helper edge proved for another
            # test can appear together in a revision without this proof.
            if any(
                trail not in proved
                and all(
                    (a, b, "call") in index.edges for a, b in zip(trail, trail[1:], strict=False)
                )
                for index, proved in ((before, before_context), (after, after_context))
            ):
                continue
            candidate = list(trail)
            context_paths.setdefault(source, candidate)
            paths.setdefault(source, candidate)
    comparison_helpers = set()
    helper_calls: dict[str, str] = {}
    helper_incoming: dict[str, set[str]] = defaultdict(set)
    if equality in (
        True,
        "comparison-helper",
        "dictionary-comparison-helper",
        "namespace-callback",
    ):
        comparison_helpers = add_comparison_helper_edges(
            before, allow_dictionary=equality != "comparison-helper"
        ) | add_comparison_helper_edges(after, allow_dictionary=equality != "comparison-helper")
        if equality in (True, "namespace-callback"):
            comparison_helpers |= add_namespace_callback_edges(
                before
            ) | add_namespace_callback_edges(after)
        for source, target in sorted(comparison_helpers):
            if (
                target in active_targets
                and source not in call_paths
                and source not in fixture_paths
                and source not in added_calls
                and source not in context_paths
            ):
                helper_calls.setdefault(source, target)
                helper_incoming[target].add(source)
                paths.setdefault(source, [source, target])
    # A new helper edge can strengthen an existing fallback. Require both hops
    # in the same source index and give previously resolved witnesses precedence.
    fresh_paths: dict[str, list[str]] = {}
    fresh_incoming: dict[str, set[str]] = defaultdict(set)
    for index in (before, after):
        receivers = index_local_receivers(index) | index_package_methods(index)
        if fixtures:
            receivers |= index_module_fixture_calls(index)
            receivers |= index_fixture_instances(index)
        for source, target in sorted(receivers):
            fresh_incoming[target].add(source)
            if target in active_targets and source not in changed:
                fresh_paths.setdefault(source, [source, target])
                paths.setdefault(source, [source, target])
        for helper, target in sorted(index_fresh_methods(index)):
            fresh_incoming[target].add(helper)
            if target in active_targets:
                for source, callee, kind in sorted(index.edges):
                    if callee == helper and kind == "call" and index.nodes[source].kind == "test":
                        candidate = [source, helper, target]
                        fresh_paths.setdefault(source, candidate)
                        paths.setdefault(source, candidate)
    # Enumerating a class observes the member set, not execution of a
    # method body. Keep these reads local to this test and out of call BFS.
    members = inherited_reads(before) | inherited_reads(after)
    members |= construction_reads(before) | construction_reads(after)
    members |= local_class_reads(before) | local_class_reads(after)
    # A property load also enters its getter. Unlike enumerating functions,
    # it can witness a body edit to a member present on both sides.
    properties = setup_property_reads(before) | setup_property_reads(after)
    member_targets: dict[str, str] = {}
    for source, target in sorted(members | properties):
        if (
            target in active_targets
            and source not in changed
            and (
                (source, target) in properties
                or target not in before.nodes
                or target not in after.nodes
            )
        ):
            data_incoming[target].add(source)
            member_targets.setdefault(source, target)
            paths.setdefault(source, [source, target])
    if (
        members
        or properties
        or old_fixtures
        or new_fixtures
        or comparisons
        or added_incoming
        or context_incoming
        or comparison_helpers
        or fresh_incoming
        or outer_before
        or outer_after
        or old_consumed
        or new_consumed
        or attempts
        or old_lists
        or new_lists
    ):
        edges = merge_edges(before, after)
    # Keep every previously established path, including independent fallbacks.
    for fixture_path in sorted(fixture_repr_paths(fallback) | fixture_getter_paths(fallback)):
        paths.setdefault(fixture_path[0], list(fixture_path))
    recommendations = []
    for sid in sorted(paths):
        if nodes[sid].kind != "test" or sid not in after.nodes:
            continue
        helper_target = helper_calls.get(sid)
        proof = added_calls.get(sid) or helper_target
        injection = fixture_paths.get(sid)
        context_path = context_paths.get(sid)
        fresh = fresh_paths.get(sid)
        resolved = call_paths.get(sid) or injection or context_path or fresh
        precise = proof is not None or resolved is not None
        path = [sid, proof] if proof else resolved or paths[sid]
        # Data dependencies keep the conservative score and module edge kind.
        data_target = member_targets.get(sid, export_targets.get(sid, path[-1]))
        data_read = not precise and (
            sid in member_targets or len(path) > 2 and sid in data_incoming.get(data_target, ())
        )
        if data_read:
            path = [sid, data_target]
        distance = len(path) - 1
        incoming = reverse[path[-1]]
        if data_read:
            incoming = incoming | data_incoming[path[-1]]
        elif helper_target:
            incoming = incoming | helper_incoming[helper_target]
        elif proof:
            incoming = incoming | added_incoming[proof]
        elif context_path:
            incoming = incoming | context_incoming[path[-1]]
        if fresh and path == fresh:
            incoming = incoming | fresh_incoming[path[-1]]
        fan_in = len(incoming)
        score = min(100, max(1, (90 if precise else 50) - 10 * distance + min(10, fan_in)))
        reason = "Resolved call path" if precise else "Conservative module/import dependency"
        if distance == 0:
            reason = "Test itself changed"
        # Edges are sorted by (source, target, kind), preferring call on a tied pair.
        # Retain scoring and typed-edge preference while identifying each exact hop.
        if data_read:
            used_edges = [edges[(sid, path[-1], "module")]]
        elif proof:
            used_edges = [edges[(sid, proof, "call")]]
        elif injection:
            reason = "Resolved fixture dependency"
            used_edges = [edges[(sid, injection[1], "fixture")]]
            used_edges.extend(
                edges[(a, b, "call")] for a, b in zip(path[1:], path[2:], strict=False)
            )
        elif context_path or (fresh and path == fresh):
            used_edges = [edges[(a, b, "call")] for a, b in zip(path, path[1:], strict=False)]
        else:
            original = [typed_pairs[(a, b)][0] for a, b in zip(path, path[1:], strict=False)]
            used_edges = [edges[(e.source, e.target, e.kind)] for e in original]
        in_before = sid in before.nodes and all(e.before for e in used_edges)
        in_after = sid in after.nodes and all(e.after for e in used_edges)
        recommendations.append(
            Recommendation(
                symbol=sid,
                score=score,
                distance=distance,
                reason=reason,
                evidence_path=path,
                evidence_edges=[e.id for e in used_edges],
                path_revision="both"
                if in_before and in_after
                else "before"
                if in_before
                else "after"
                if in_after
                else "mixed",
            )
        )
    recommendations.sort(key=lambda item: (-item.score, item.symbol))
    return Report(
        schema_version="2.1" if old_fixtures or new_fixtures else "2.0",
        label=request.label,
        nodes=[nodes[sid] for sid in sorted(nodes)],
        edges=[edges[key] for key in sorted(edges)],
        changed=changed,
        changes=[
            SymbolChange(
                symbol=sid,
                path=nodes[sid].path,
                status="added"
                if sid not in before.nodes
                else "removed"
                if sid not in after.nodes
                else "modified",
                before=before.ranges.get(sid),
                after=after.ranges.get(sid),
            )
            for sid in changed
        ],
        source_files=[
            SourceFile(path=path, before=before.sources.get(path), after=after.sources.get(path))
            for path in sorted({nodes[sid].path for sid in changed})
        ],
        removed=sorted(before.nodes.keys() - after.nodes.keys()),
        impacted=sorted(set(paths) - set(changed)),
        recommendations=recommendations,
        warnings=sorted(
            set(
                before.warnings
                + after.warnings
                + [
                    "Static analysis is incomplete: dynamic dispatch, fixtures, "
                    "reflection, re-exports, "
                    "inheritance and runtime imports may hide dependencies. "
                    "Keep the full test suite as a gate.",
                    "Risk scores prioritize review; they are not calibrated failure probabilities.",
                ]
            )
        ),
        stats={
            "files_base": len(request.base.files),
            "files_head": len(request.head.files),
            "symbols": len(nodes),
            "edges": len(edges),
            "changed": len(changed),
            "impacted": len(set(paths) - set(changed)),
            "recommended_tests": len(recommendations),
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
        },
    )
