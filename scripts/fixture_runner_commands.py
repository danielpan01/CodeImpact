"""Recognize command syntax. No parsing of target commands by the host shell or getopt."""

import ast

from codeimpact.real_evaluate import require
from scripts.atlas_core import body, only
from scripts.fixture_runner_syntax import distinct, parameters
from scripts.logging_syntax import literal, shape

# The help parser is constructed but never used for argument validation.
PARSER = """V_p = argparse.ArgumentParser(description=X_desc, epilog=textwrap.dedent(X_ep),
    formatter_class=argparse.RawDescriptionHelpFormatter)
V_p.add_argument('-v','--verbose',action='store_true',help=X_a)
V_group = V_p.add_mutually_exclusive_group(required=True)
V_group.add_argument('-l','--level',type=int,default=0,help=X_b)
V_group.add_argument('-d','--directory',type=str,help=X_c)
V_p.add_argument(X_key,type=str,help=X_d)
V_p.add_argument(X_rest,nargs='*',type=str,default=[],help=X_e)
return V_p"""

OPTIONS = """V_options, V_command = getopt(V_arg,'hvl:d:', ['help','verbose','level=','directory='])
for V_flag,V_value in V_options:
    if V_flag in ('-h','--help'):
        V_parser.print_help()
        return 0
    elif V_flag in ('-v','--verbose'):
        V_verbose = True
    elif V_flag in ('-d','--directory'):
        if V_level != 0:
            raise GetoptError(X_conflict)
        try:
            V_directory = Path(V_value).resolve()
        except Exception:
            raise GetoptError(X_bad_dir,V_flag)
    elif V_flag in ('-l','--level'):
        if V_directory is not None:
            raise GetoptError(X_both)
        try:
            V_level = int(V_value)
            if V_level < 0:
                raise ValueError
        except Exception:
            raise GetoptError(X_bad_level,V_flag)
if not V_command or not shlex.split(V_command[0]):
    raise GetoptError(X_missing)
"""

SIMPLE = """V_options,V_command = getopt(V_arg,'h',['help'])
for V_flag,V_value in V_options:
    if V_flag in ('-h','--help'):
        return 0
if not V_command or not shlex.split(V_command[0]):
    return 1
"""

SPLIT = """V_exe, *V_tail = V_command
V_exe, *V_args = shlex.split(V_exe)
V_args = [*V_args, *V_tail]
"""

DIRECTORY = """if V_level == 0 and V_directory is None:
    V_directory = Path.cwd()
elif V_level > 0:
    try:
        V_rel = Path(V_args[-1]).resolve().relative_to(Path.cwd())
        V_parents = V_rel.parents
        if len(V_parents) - 1 < V_level:
            raise Exception(X_short)
        V_directory = V_parents[-V_level - 1]
    except Exception as V_error:
        print(V_error,file=sys.stderr)
        return 1
"""


def parser(s, name):
    require(
        s.helpers.keys() == {name} and {"argparse", "textwrap", "GetoptError"} <= s.modules,
        "Parser dependencies",
    )
    fn = s.helpers[name]
    require(not parameters(fn) and not fn.decorator_list, "Unverified parser")
    h = shape(body(fn), PARSER)
    distinct([h["p"], h["group"]])
    for key in ("desc", "ep", "a", "b", "c", "d", "e", "key", "rest"):
        require(type(literal(h[key])) is str, "Dynamic parser message")
    names = [literal(h[k]) for k in ("key", "rest")]
    require(all(x.isidentifier() for x in names), "Parser positional")
    distinct(names)
    return fn


class Program:
    """Collect source sites and enforce one closed, non-interleaved prefix."""

    def __init__(self, s):
        fn = s.entry
        require({"getopt", "shlex", "shutil", "sys", "Path"} <= s.modules, "Missing dependency")
        require(
            not fn.decorator_list
            and not fn.type_params
            and not fn.args.posonlyargs
            and not fn.args.kwonlyargs
            and not fn.args.vararg
            and not fn.args.kwarg
            and literal(only(fn.args.defaults)) is None,
            "Unsupported entry",
        )
        self.arg = only(fn.args.args).arg
        rows = body(fn)
        self.default = rows[0]
        names = shape(self.default, "if V_arg is None:\n V_arg = sys.argv[1:]", arg=self.arg)
        self.parser = None
        if s.helpers:
            names = shape(
                rows[1:5],
                """V_parser = V_factory()
V_directory = None
V_level = 0
V_verbose = False""",
                **names,
            )
            self.parser = parser(s, names["factory"])
            self.create = rows[1]
            block = rows[5]
            require(
                type(block) is ast.Try and not block.finalbody and not block.orelse,
                "Unsupported option flow",
            )
            require(
                isinstance(only(block.handlers).type, ast.Name)
                and block.handlers[0].type.id == "GetoptError",
                "Exception handler",
            )
            seq = block.body
            names = shape(
                seq,
                OPTIONS + SPLIT + "if V_level > 0 and not V_args:\n raise GetoptError(X_file)",
                **names,
            )
            self.directory = rows[6]
            names = shape(self.directory, DIRECTORY, **names)
            tail = rows[7:]
            error = "print(X_message,file=sys.stderr)\n return 1"
        else:
            seq = rows[1:7]
            names = shape(seq, SIMPLE + SPLIT, **names)
            self.directory = rows[7]
            names = shape(rows[7], "V_directory = Path.cwd()", **names)
            tail = rows[8:]
            error = "return 1"
        self.options, self.loop, self.present, self.unpack, self.split, self.extend = seq[:6]
        self.level = seq[6] if self.parser else None
        self.exists, self.lookup, self.found, local, self.iteration = tail[:5]
        names = shape(self.exists, "if not V_directory.is_dir():\n " + error, **names)
        names.pop("message", None)
        names = shape(self.lookup, "V_path = shutil.which(V_exe)", **names)
        names = shape(self.found, "if V_path:\n V_exe = V_path\nelse:\n " + error, **names)
        require(local is s.local and not local.decorator_list, "Wrong helper")
        param = only(parameters(local))
        require(param != "Path", "Shadowed constructor")
        shape(
            self.iteration,
            "V_exe, *V_args = [V_fn(V_x) for V_x in [V_exe, *V_args]]",
            fn=local.name,
            exe=names["exe"],
            args=names["args"],
        )
        self.call = self.iteration.value.elt
        require(self.call.args[0].id != local.name, "Comprehension shadow")
        distinct([local.name] + [x for x in names.values() if type(x) is str])
        self.names = names
        first = body(local)[0]
        self.operation = shape(first, "V_var = X_rhs")["rhs"]
        template = "Path(V_arg).resolve()" if s.side == "base" else "Path(V_arg)"
        shape(self.operation, template, arg=param)
        self.construction = self.operation.func.value if s.side == "base" else self.operation
