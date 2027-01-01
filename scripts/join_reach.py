"""Offline first-arrival evidence for two audited Pandance join routes.

The package is a fixed, reviewed dependency. Interpret bounded table inputs
as data, never importing the package, the harness or its dependencies.
"""

import ast
from datetime import datetime
from operator import ge, gt, le, lt

from codeimpact.real_evaluate import canonical_hash

TEST = "test/test_ops.py"
SOURCE = "pandance/pandance.py"
CARTESIAN = "_cartesian_join_with_mem_check"
ESTIMATE = "_estimate_mem_cost_cartesian"
# Entire non-test environments, including the facade, literal exports,
# helper bodies and all competing module paths. See docs/MISSED_TESTS.md.
ENVIRONMENT = {
    "base": "acaa9b15a8548778fa50d5cb9d30f7741d790a8f20952481714d2fba8780ae7f",
    "head": "14da50afc05fbf1949ca73038b2037e25cad11c1e160350e1ef200f8363c0089",
}
HEADERS = "1cdb810102d1d305a845abb7dc4ede22ef43fd3dbe40176c2534f2fd0aca06f0"
RELATIONS = {"<": lt, "<=": le, ">": gt, ">=": ge}


def disjoint(left, right, how):
    """Reconstruct the short-side choice and two guards before a Cartesian call."""
    if not left or not right or how not in RELATIONS:
        return None
    swap = len(left) > len(right)
    query, lookup = (right, left) if swap else (left, right)
    relation = how.translate(str.maketrans("<>", "><")) if swap else how
    lo, hi = min(query), max(query)
    first, last = min(lookup), max(lookup)
    if lo <= last and hi >= first:
        return None
    if not RELATIONS[relation](hi, first):
        return None
    return dict(
        shorter="right" if swap else "left", query=[lo, hi], lookup=[first, last], relation=relation
    )


def timestamps(values):
    result = []
    for value in values:
        moment = datetime.fromisoformat(value)
        if not 2000 <= moment.year <= 2030 or moment.isoformat(" ", "minutes") != value:
            raise ValueError("Outside the reviewed minute format")
        result.append((moment.toordinal() * 24 + moment.hour) * 60 + moment.minute)
    return result


def matches(left, right, radius):
    """A nanosecond above the upper bound includes equality on whole minutes."""
    if not left or not right:
        return []
    intervals = [(v - radius, v + radius) for v in right]
    return [
        [i, j]
        for i, v in enumerate(left)
        for j, (start, end) in enumerate(intervals)
        if start <= v <= end
    ]


def vector(node, kind):
    if not isinstance(node, ast.List) or not 1 <= len(node.elts) <= 16:
        raise ValueError("Expected a short literal column")
    values = []
    for item in node.elts:
        if not isinstance(item, ast.Constant) or type(item.value) is not kind:
            raise ValueError("Unproved column element")
        if kind is int and item.value > 1_000_000:
            raise ValueError("Outside the integer bound")
        values.append(item.value)
    return values


def calls(node, spelling):
    return [
        c for c in ast.walk(node) if isinstance(c, ast.Call) and ast.unparse(c.func) == spelling
    ]


def capture(statement, source):
    """Match a complete statement. A CAP_ name binds an inert expression exactly once."""
    result = {}

    def visit(expected, actual):
        if isinstance(expected, ast.Name) and expected.id.startswith("CAP_"):
            result[expected.id[4:]] = actual
            return
        if type(expected) is not type(actual):
            raise ValueError("Different syntax")
        if isinstance(expected, ast.AST):
            for name, field in ast.iter_fields(expected):
                visit(field, getattr(actual, name))
        elif isinstance(expected, list):
            for a, b in zip(expected, actual, strict=True):
                visit(a, b)
        elif expected != actual:
            raise ValueError("Different binding or value")

    visit(ast.parse(source).body[0], statement)
    return result


def literal_prices(statement, name):
    parts = capture(
        statement,
        f"{name} = pd.DataFrame(list(zip(CAP_keys, np.array(CAP_prices, dtype='int'))), "
        "columns=['item','price']).sort_values('price', ascending=False).reset_index(drop=True)",
    )
    keys = vector(parts["keys"], str)
    return vector(parts["prices"], int)[: len(keys)]


def literal_dates(statement, name):
    parts = capture(
        statement,
        f"{name} = pd.DataFrame({{'event': CAP_events, 'obs_time': pd.to_datetime(CAP_times)}})",
    )
    names = vector(parts["events"], str)
    values = timestamps(vector(parts["times"], str))
    if len(names) != len(values):
        raise ValueError("Uneven columns")
    return values


def ranges(fn, body):
    # Only the audited integer strategies and the following range expressions.
    capture(body[0], "assume(len_overlap <= min(len_a, len_b))")
    capture(body[1], "df_a = pd.DataFrame(range(0,len_a),columns=['val'])")
    capture(
        body[2],
        "df_b = pd.DataFrame(range(len_a-len_overlap, len_a-len_overlap+len_b),columns=['val'])",
    )
    capture(body[3], "result = dance.ineq_join(df_a,df_b,on='val',how='<')")
    bounds = {k.arg: [v.value for v in k.value.args] for k in fn.decorator_list[0].keywords}
    # Choose the least permitted positive lengths and a disjoint offset.
    a, b = (max(1, bounds[name][0]) for name in ("len_a", "len_b"))
    example = dict(len_a=a, len_b=b, len_overlap=0)
    if not all(bounds[k][0] <= v <= bounds[k][1] for k, v in example.items()):
        raise ValueError("No disjoint example")
    return list(range(a)), list(range(a, a + b)), example


def hours(fn, body):
    capture(body[0], "assume(data_range_start <= data_range_end)")
    capture(
        body[1],
        "time_data_a = pd.DataFrame({'time': "
        "pd.date_range(data_range_start,data_range_end,freq='h')}).reset_index()",
    )
    capture(
        body[2],
        "time_data_b = pd.DataFrame({'time': pd.date_range("
        "data_range_end-datetime.timedelta(),data_range_end,freq='h')}).reset_index()",
    )
    # Equal endpoints satisfy assume and produce two singleton hourly ranges.
    bounds = [
        {
            v.arg: datetime(*(n.value for n in v.value.args))
            for v in k.value.keywords
            if v.arg in ("min_value", "max_value")
        }
        for k in fn.decorator_list[0].keywords
    ]
    start = max(r["min_value"] for r in bounds)
    if not all(start <= r["max_value"] for r in bounds):
        raise ValueError("No common endpoint")
    example = dict.fromkeys(("data_range_start", "data_range_end"), start.isoformat(" ", "minutes"))
    column = timestamps([example["data_range_start"]])
    return column, column, example


def timed_call(body, hourly):
    if hourly:
        capture(
            body[0],
            "fuzzy_result = dance.fuzzy_join(time_data_a,time_data_b,on='time',"
            "tol=pd.Timedelta('1 hour')).reset_index(drop=True).sort_values("
            "['index_x','index_y']).reset_index(drop=True)",
        )
        key = "time"
    else:
        # The intervening expected table and both casts must still be present.
        if canonical_hash([ast.dump(n) for n in body[:3]]) != (
            "fb827aae744e8613b2cf80044acdd0961ed827455e04ed383cba39d43a1a0145"
        ):
            raise ValueError("Unreviewed setup")
        body = body[3:]
        capture(
            body[0],
            "fuzzy_result = dance.fuzzy_join(time_data_a,time_data_b,on='obs_time',"
            "tol=pd.Timedelta('1 minute')).sort_values(['event_x','event_y'])"
            ".reset_index(drop=True)",
        )
        key = "obs_time"
    # Sorting and assertions after entry to theta_join are not prerequisites.
    inner = body[1].value if isinstance(body[1], ast.Assign) else None
    while isinstance(inner, ast.Call) and isinstance(inner.func, ast.Attribute):
        if inner.func.attr not in ("sort_values", "reset_index"):
            break
        inner = inner.func.value
    if not isinstance(inner, ast.Call):
        raise ValueError("No eager call")
    parts = capture(
        ast.Expr(value=inner),
        f"dance.theta_join(time_data_a,time_data_b,on='{key}',condition=CAP_predicate)",
    )
    pred = parts["predicate"]
    if not isinstance(pred, ast.Lambda) or pred.args.defaults or pred.args.kwonlyargs:
        raise ValueError("Unknown condition construction")
    (prior,) = calls(body[0], "dance.fuzzy_join")
    return inner, [prior.lineno, prior.end_lineno]


def entry(fn):
    # A later local store also shadows a global at the first lookup.
    for node in ast.walk(fn):
        if isinstance(
            node,
            (
                ast.Import,
                ast.ImportFrom,
                ast.Global,
                ast.Nonlocal,
                ast.Match,
                ast.ExceptHandler,
                ast.ClassDef,
                ast.AsyncFunctionDef,
                ast.TypeAlias,
                ast.Yield,
                ast.YieldFrom,
                ast.Await,
            ),
        ):
            return None
        if isinstance(node, ast.FunctionDef) and node is not fn:
            return None
        if (
            isinstance(node, ast.Name)
            and not isinstance(node.ctx, ast.Load)
            and node.id
            in ("pd", "np", "list", "zip", "dance", "datetime", "assume", "min", "range")
        ):
            return None
    body = fn.body[1:] if ast.get_docstring(fn) is not None else fn.body
    if len(body) < 3:
        return None
    args = [a.arg for a in fn.args.args]
    example = {}
    if args == ["len_a", "len_b", "len_overlap"] and len(body) >= 4:
        left, right, example = ranges(fn, body)
        call = body[3].value
    elif not args and isinstance(body[0], ast.Assign) and calls(body[0], "zip"):
        left = literal_prices(body[0], "left_df")
        right = literal_prices(body[1], "right_df")
        capture(
            body[2],
            "result=dance.ineq_join(left_df,right_df,on='price',how=CAP_how,"
            "suffixes=('_left','_right'))",
        )
        call = body[2].value
    else:
        hourly = args == ["data_range_start", "data_range_end"]
        if hourly and len(body) >= 5:
            left, right, example = hours(fn, body)
            call, prior = timed_call(body[3:], True)
        elif not args and len(body) >= 7:
            left = literal_dates(body[0], "time_data_a")
            right = literal_dates(body[1], "time_data_b")
            call, prior = timed_call(body[2:], False)
        else:
            return None
        pairs = matches(left, right, 60 if hourly else 1)
        if not pairs or len(set(left)) != len(left) or len(set(right)) != len(right):
            return None
        return call, dict(rows=[len(left), len(right)], example=example, fuzzy=prior, matches=pairs)
    how = next(k.value for k in call.keywords if k.arg == "how")
    if not isinstance(how, ast.Constant) or type(how.value) is not str:
        return None
    guard = disjoint(left, right, how.value)
    if not guard:
        return None
    return call, dict(rows=[len(left), len(right)], example=example, guard=guard)


def span(node):
    return [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]


def path(test, call, functions):
    """Cite calls in their owning definitions, stopping at entry to the edit."""
    entry = call.func.attr
    (bridge,) = calls(functions[entry], CARTESIAN)
    (estimate,) = calls(functions[CARTESIAN], ESTIMATE)
    change = functions[ESTIMATE].body[4]
    return [
        {"symbol": sid, "site": span(site)}
        for sid, site in (
            (test, call),
            (f"{SOURCE}::{entry}", bridge),
            (f"{SOURCE}::{CARTESIAN}", estimate),
            (f"{SOURCE}::{ESTIMATE}", change),
        )
    ]


def inspect(files, side):
    if len(files) != 6 or TEST not in files or sum(map(len, files.values())) > 150_000:
        return {}
    if canonical_hash({p: v for p, v in files.items() if p != TEST}) != ENVIRONMENT[side]:
        return {}
    tree = ast.parse(files[TEST])
    if sum(1 for _ in ast.walk(tree)) > 10_000:
        return {}
    functions = {n.name: n for n in ast.parse(files[SOURCE]).body if isinstance(n, ast.FunctionDef)}
    tests = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            if node.name in tests or not node.name.startswith("test_"):
                return {}
            tests[node.name] = node
    # Validate the module and decorators before inspecting any strategy arguments.
    bodies = {}
    for name, fn in tests.items():
        bodies[name] = fn.body
        fn.name, fn.body = "test", []
    if canonical_hash(ast.dump(tree)) != HEADERS:
        return {}
    result = {}
    for name, fn in tests.items():
        fn.name, fn.body = name, bodies[name]
        signature = ast.dump(fn)
        try:
            reached = entry(fn)
        except ValueError:
            reached = None
        if reached:
            call, facts = reached
            sid = f"{TEST}::{name}"
            result[sid] = (signature, facts, path(sid, call, functions))
    return result


def propose(inputs):
    """No labels, prior orders or repository identities enter this decision."""
    try:
        base, head = (inspect(inputs[s]["files"], s) for s in ("base", "head"))
    except (SyntaxError, ValueError, RecursionError, OverflowError):
        return {}
    claims = {}
    for sid in sorted(base.keys() & head.keys()):
        if base[sid][:2] != head[sid][:2]:
            continue
        facts = base[sid][1]
        needs = ["ordinary-imports", "pandas-columns"]
        if "fuzzy" in facts:
            needs.append("timestamp-intervals")
        elif not facts["example"]:
            needs.append("numpy-integers")
        if facts["example"]:
            needs.append("generated-example")
        claims[sid] = dict(assumptions=needs, inputs=facts, base=base[sid][2], head=head[sid][2])
    return claims
