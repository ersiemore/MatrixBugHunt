import ast
import operator


class CodeRunResult:
    def __init__(self, output, variables, error=""):
        self.output = output
        self.variables = variables
        self.error = error

    @property
    def door_open(self):
        return self.variables.get("door_open") is True


class DoorReference:
    def __init__(self, runner):
        self.runner = runner

    def __repr__(self):
        if self.runner.variables.get("door_open") is True:
            return "<Дверь: открыта>"
        return "<Дверь: закрыта>"


class CodeError(Exception):
    pass


class CodeRunner:
    MAX_SOURCE_LENGTH = 6000
    MAX_STEPS = 1000
    MAX_RANGE_LENGTH = 100
    MAX_OUTPUT_LENGTH = 4000
    MAX_NUMBER = 1_000_000_000
    RESERVED_NAMES = {"door", "print", "len", "range", "int", "str", "bool"}

    SYNTAX_MESSAGES = [
        ("expected ':'", "пропущено двоеточие ':'"),
        ("unexpected indent", "лишний отступ"),
        ("expected an indented block", "после ':' нужен отступ в 4 пробела"),
        ("unindent does not match", "отступ не совпадает с соседними строками"),
        ("unterminated string", "не закрыта кавычка у строки"),
        ("was never closed", "не закрыта скобка"),
        ("unmatched", "лишняя закрывающая скобка"),
        ("invalid character", "недопустимый символ"),
        ("Maybe you meant '==' or ':=' instead of '='", "в условии нужно '==', а не '='"),
        ("invalid syntax", "неверный синтаксис"),
    ]

    CONSTRUCTION_NAMES = {
        "Import": "import",
        "ImportFrom": "from ... import",
        "FunctionDef": "def (функции)",
        "Return": "return",
        "Break": "break",
        "Continue": "continue",
        "Subscript": "обращение по индексу a[i]",
        "Dict": "словари",
        "Set": "множества",
        "ListComp": "генераторы списков",
        "JoinedStr": "f-строки",
        "ClassDef": "классы",
        "Lambda": "lambda",
        "Try": "try / except",
        "With": "with",
    }

    FUNCTIONS = {
        "len": len,
        "int": int,
        "str": str,
        "bool": bool,
        "abs": abs,
        "min": min,
        "max": max,
        "round": round,
    }

    BINARY_OPERATIONS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
    }

    COMPARE_OPERATIONS = {
        ast.Eq: operator.eq,
        ast.NotEq: operator.ne,
        ast.Lt: operator.lt,
        ast.LtE: operator.le,
        ast.Gt: operator.gt,
        ast.GtE: operator.ge,
        ast.Is: operator.is_,
        ast.IsNot: operator.is_not,
        ast.In: operator.contains,
        ast.NotIn: operator.contains,
    }

    def __init__(self):
        self.variables = {}
        self.output_parts = []
        self.step_count = 0

    def run(self, source, inputs=None):
        self.variables = {
            "door_open": False,
            "door_locked": True,
            "door": DoorReference(self),
        }
        if inputs:
            self.variables.update(inputs)
        self.output_parts = []
        self.step_count = 0

        if len(source) > self.MAX_SOURCE_LENGTH:
            return self._make_result("Код слишком длинный (лимит 6000 символов).")

        try:
            tree = ast.parse(source, mode="exec")
        except RecursionError:
            return self._make_result("SyntaxError: слишком глубокая вложенность.")
        except SyntaxError as error:
            line = error.lineno or 1
            return self._make_result(f"SyntaxError в строке {line}: {self._translate_syntax(error.msg)}")

        try:
            self._execute_block(tree.body)
        except CodeError as error:
            return self._make_result(str(error))
        except ZeroDivisionError:
            return self._make_result("ZeroDivisionError: деление на ноль.")
        except (ArithmeticError, TypeError, ValueError, IndexError) as error:
            return self._make_result(f"{type(error).__name__}: {error}")
        except RecursionError:
            return self._make_result("RecursionError: слишком глубокая вложенность.")

        return self._make_result()

    def _translate_syntax(self, message):
        message = message or ""
        for english, russian in self.SYNTAX_MESSAGES:
            if english in message:
                return russian
        return message or "неверный синтаксис"

    def _make_result(self, error=""):
        output = "".join(self.output_parts)[:self.MAX_OUTPUT_LENGTH]
        variables = {
            name: value
            for name, value in self.variables.items()
            if not isinstance(value, DoorReference)
        }
        return CodeRunResult(output, variables, error)

    def _set_variable(self, name, value, node):
        self._validate_value(value, node)
        self.variables[name] = value
        if name == "door_open":
            self.variables["door_locked"] = value is not True

    def _check_name_is_free(self, name, node):
        if name in self.RESERVED_NAMES:
            self._fail(node, f"имя '{name}' занято игрой, выбери другое")

    def _tick(self, node):
        self.step_count += 1
        if self.step_count > self.MAX_STEPS:
            self._fail(node, "слишком много шагов, похоже на бесконечный цикл")

    def _fail(self, node, message):
        line = getattr(node, "lineno", 1)
        raise CodeError(f"Строка {line}: {message}")

    def _execute_block(self, statements):
        for statement in statements:
            self._tick(statement)
            self._execute_statement(statement)

    def _execute_statement(self, node):
        if isinstance(node, ast.Expr):
            self._evaluate(node.value)
        elif isinstance(node, ast.Assign):
            self._execute_assign(node)
        elif isinstance(node, ast.AnnAssign):
            self._execute_annotated_assign(node)
        elif isinstance(node, ast.AugAssign):
            self._execute_augmented_assign(node)
        elif isinstance(node, ast.If):
            branch = node.body if self._evaluate(node.test) else node.orelse
            self._execute_block(branch)
        elif isinstance(node, ast.For):
            self._execute_for(node)
        elif isinstance(node, ast.While):
            self._execute_while(node)
        elif isinstance(node, ast.Pass):
            pass
        else:
            self._fail_unsupported(node)

    def _fail_unsupported(self, node):
        type_name = type(node).__name__
        name = self.CONSTRUCTION_NAMES.get(type_name, type_name)
        self._fail(node, f"{name} пока недоступно в этом терминале")

    def _execute_assign(self, node):
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            self._fail(node, "присваивай значение одной переменной за раз")
        name = node.targets[0].id
        self._check_name_is_free(name, node)
        self._set_variable(name, self._evaluate(node.value), node)

    def _execute_annotated_assign(self, node):
        if not isinstance(node.target, ast.Name) or node.value is None:
            self._fail(node, "используй простое присваивание")
        name = node.target.id
        self._check_name_is_free(name, node)
        self._set_variable(name, self._evaluate(node.value), node)

    def _execute_augmented_assign(self, node):
        if not isinstance(node.target, ast.Name):
            self._fail(node, "изменять можно только простую переменную")
        name = node.target.id
        if name not in self.variables:
            self._fail(node, f"NameError: имя '{name}' не определено")

        left = self.variables[name]
        right = self._evaluate(node.value)
        if isinstance(node.op, ast.Add):
            value = left + right
        elif isinstance(node.op, ast.Sub):
            value = left - right
        else:
            self._fail(node, "поддерживаются только += и -=")
        self._set_variable(name, value, node)

    def _execute_for(self, node):
        if not isinstance(node.target, ast.Name):
            self._fail(node, "используй одну переменную цикла")
        self._check_name_is_free(node.target.id, node)

        values = self._evaluate(node.iter)
        if not isinstance(values, (range, list, tuple, str)):
            self._fail(node, "for перебирает только range, списки, кортежи и строки")
        if len(values) > self.MAX_RANGE_LENGTH:
            self._fail(node, "в цикле не больше 100 элементов")

        for value in values:
            self._set_variable(node.target.id, value, node)
            self._execute_block(node.body)
        self._execute_block(node.orelse)

    def _execute_while(self, node):
        while self._evaluate(node.test):
            self._tick(node)
            self._execute_block(node.body)
        self._execute_block(node.orelse)

    def _evaluate(self, node):
        if isinstance(node, ast.Constant):
            return self._evaluate_constant(node)
        if isinstance(node, ast.Name):
            if node.id not in self.variables:
                self._fail(node, f"NameError: имя '{node.id}' не определено")
            return self.variables[node.id]
        if isinstance(node, ast.Attribute):
            return self._evaluate_door_property(node)
        if isinstance(node, ast.List):
            value = [self._evaluate(item) for item in node.elts]
            self._validate_value(value, node)
            return value
        if isinstance(node, ast.Tuple):
            value = tuple(self._evaluate(item) for item in node.elts)
            self._validate_value(value, node)
            return value
        if isinstance(node, ast.BinOp):
            return self._evaluate_binary(node)
        if isinstance(node, ast.UnaryOp):
            return self._evaluate_unary(node)
        if isinstance(node, ast.BoolOp):
            return self._evaluate_bool(node)
        if isinstance(node, ast.Compare):
            return self._evaluate_compare(node)
        if isinstance(node, ast.IfExp):
            branch = node.body if self._evaluate(node.test) else node.orelse
            return self._evaluate(branch)
        if isinstance(node, ast.Call):
            return self._call(node)

        self._fail_unsupported(node)

    def _evaluate_constant(self, node):
        value = node.value
        if type(value) not in (bool, int, float, str, type(None)):
            self._fail(node, "такой тип значения не поддерживается")
        self._validate_value(value, node)
        return value

    def _evaluate_door_property(self, node):
        if not isinstance(node.value, ast.Name) or node.value.id != "door":
            self._fail(node, "доступны только свойства двери: door.is_open, door.is_locked")
        if node.attr == "is_open":
            return self.variables["door_open"]
        if node.attr == "is_locked":
            return self.variables["door_locked"]
        self._fail(node, f"у двери нет свойства '{node.attr}'")

    def _evaluate_binary(self, node):
        left = self._evaluate(node.left)
        right = self._evaluate(node.right)
        operation = self.BINARY_OPERATIONS.get(type(node.op))
        if operation is None:
            self._fail(node, "этот математический оператор не поддерживается")

        if isinstance(node.op, ast.Mult):
            self._check_repeat_size(left, right, node)
            self._check_repeat_size(right, left, node)

        value = operation(left, right)
        self._validate_value(value, node)
        return value

    def _check_repeat_size(self, sequence, count, node):
        if (
            isinstance(sequence, (str, list, tuple))
            and isinstance(count, int)
            and len(sequence) * max(0, count) > self.MAX_OUTPUT_LENGTH
        ):
            self._fail(node, "слишком длинная строка или список")

    def _evaluate_unary(self, node):
        value = self._evaluate(node.operand)
        if isinstance(node.op, ast.Not):
            return not value
        if isinstance(node.op, ast.USub):
            return -value
        if isinstance(node.op, ast.UAdd):
            return +value
        self._fail(node, "этот оператор не поддерживается")

    def _evaluate_bool(self, node):
        result = None
        for item in node.values:
            result = self._evaluate(item)
            if isinstance(node.op, ast.And) and not result:
                return result
            if isinstance(node.op, ast.Or) and result:
                return result
        return result

    def _evaluate_compare(self, node):
        left = self._evaluate(node.left)
        for operation_node, comparator in zip(node.ops, node.comparators):
            right = self._evaluate(comparator)
            if not self._compare(operation_node, left, right, node):
                return False
            left = right
        return True

    def _compare(self, operation_node, left, right, node):
        operation = self.COMPARE_OPERATIONS.get(type(operation_node))
        if operation is None:
            self._fail(node, "это сравнение не поддерживается")
        if isinstance(operation_node, ast.In):
            return operation(right, left)
        if isinstance(operation_node, ast.NotIn):
            return not operation(right, left)
        return operation(left, right)

    def _call(self, node):
        if isinstance(node.func, ast.Attribute):
            return self._call_door_command(node)
        if not isinstance(node.func, ast.Name):
            self._fail(node, "такой вызов функции недоступен")

        name = node.func.id
        arguments = [self._evaluate(argument) for argument in node.args]
        keywords = {}
        for keyword in node.keywords:
            if keyword.arg is None:
                self._fail(node, "распаковка аргументов не поддерживается")
            keywords[keyword.arg] = self._evaluate(keyword.value)

        if name == "print":
            return self._call_print(node, arguments, keywords)
        if name == "range":
            return self._call_range(node, arguments, keywords)

        function = self.FUNCTIONS.get(name)
        if function is None:
            self._fail(node, f"функция '{name}' недоступна в терминале")
        if keywords:
            self._fail(node, f"функция {name}() не принимает именованные аргументы")

        result = function(*arguments)
        self._validate_value(result, node)
        return result

    def _call_print(self, node, arguments, keywords):
        for key in keywords:
            if key not in ("sep", "end"):
                self._fail(node, "print поддерживает только sep= и end=")

        separator = keywords.get("sep", " ")
        ending = keywords.get("end", "\n")
        if not isinstance(separator, str) or not isinstance(ending, str):
            self._fail(node, "sep и end у print должны быть строками")

        text = separator.join(str(value) for value in arguments) + ending
        used = sum(len(part) for part in self.output_parts)
        remaining = self.MAX_OUTPUT_LENGTH - used
        if remaining > 0:
            self.output_parts.append(text[:remaining])
        return None

    def _call_range(self, node, arguments, keywords):
        if keywords or not 1 <= len(arguments) <= 3:
            self._fail(node, "range() принимает от одного до трёх чисел")
        result = range(*arguments)
        if len(result) > self.MAX_RANGE_LENGTH:
            self._fail(node, "range() ограничен 100 элементами")
        return result

    def _call_door_command(self, node):
        if (
            not isinstance(node.func.value, ast.Name)
            or node.func.value.id != "door"
            or node.func.attr not in ("open", "unlock", "close")
        ):
            self._fail(node, "доступны только door.open(), door.unlock() и door.close()")
        if node.args or node.keywords:
            self._fail(node, "команды двери вызываются без аргументов")

        is_open = node.func.attr in ("open", "unlock")
        self.variables["door_open"] = is_open
        self.variables["door_locked"] = not is_open
        return None

    def _validate_value(self, value, node):
        if type(value) in (int, float) and abs(value) > self.MAX_NUMBER:
            self._fail(node, "слишком большое число")
        if isinstance(value, (str, list, tuple)) and len(value) > self.MAX_OUTPUT_LENGTH:
            self._fail(node, "слишком большое значение")
        if isinstance(value, (list, tuple)):
            for item in value:
                if type(item) not in (bool, int, float, str, type(None)):
                    self._fail(node, "вложенные списки пока не поддерживаются")
