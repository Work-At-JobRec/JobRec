"""#118: no secret is hardcoded in the Flask app's configuration (NFR-003).

The API key leak threat in our security review starts with a secret committed to
the public repo. app.py used to set app.secret_key = "test"; this test fails if a
string literal is assigned to the secret key or any *KEY / *SECRET / *TOKEN setting.
"""

import ast
import os

APP_PY = os.path.join(os.path.dirname(__file__), "..", "jobrec", "app.py")
SECRET_NAMES = ("KEY", "SECRET", "TOKEN", "PASSWORD")


def _target_name(target):
    if isinstance(target, ast.Attribute):
        return target.attr
    if isinstance(target, ast.Subscript) and isinstance(target.slice, ast.Constant):
        return str(target.slice.value)
    if isinstance(target, ast.Name):
        return target.id
    return ""


def hardcoded_secrets(source):
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            for target in node.targets:
                name = _target_name(target)
                if any(word in name.upper() for word in SECRET_NAMES):
                    found.append((name, node.lineno))
    return found


def test_app_py_has_no_hardcoded_secrets():
    with open(APP_PY, encoding="utf-8") as f:
        assert hardcoded_secrets(f.read()) == []


def test_the_check_catches_the_old_hardcoded_secret_key():
    assert hardcoded_secrets('app.secret_key = "test"') == [("secret_key", 1)]
    assert hardcoded_secrets('app.config["SECRET_KEY"] = "x"') == [("SECRET_KEY", 1)]
    assert hardcoded_secrets('app.secret_key = os.environ["FLASK_SECRET_KEY"]') == []
