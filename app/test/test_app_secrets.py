"""#118: no secret is hardcoded in the Flask app's configuration (NFR-003).

The API key leak threat in our security review starts with a secret committed to
the public repo. app.py used to set app.secret_key = "test".

Scope: this test reads app.py only, and fails if a non-empty string literal is
assigned to a name, attribute or config key that ends in KEY, SECRET, TOKEN or
PASSWORD (secret_key, app.config["SECRET_KEY"], OPENAI_API_KEY, access_token).
Names that only contain one of those words, such as keyboard_layout or
token_type, are not secrets. Other files, other ways of setting configuration
(config.update(...), dict literals), and secret values committed anywhere in the
repo or its history are covered by the Gitleaks scan on every push (#123, TC-045).
"""

import ast
import os
import re

APP_PY = os.path.join(os.path.dirname(__file__), "..", "jobrec", "app.py")
SECRET_WORDS = {"KEY", "SECRET", "TOKEN", "PASSWORD"}


def _target_name(target):
    if isinstance(target, ast.Attribute):
        return target.attr
    if isinstance(target, ast.Subscript) and isinstance(target.slice, ast.Constant):
        return str(target.slice.value)
    if isinstance(target, ast.Name):
        return target.id
    return ""


def _is_secret_name(name):
    # Split snake_case, kebab-case and camelCase into words and check the last one
    words = re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|[0-9]+", name)
    return bool(words) and words[-1].upper() in SECRET_WORDS


def hardcoded_secrets(source):
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)                 and isinstance(node.value.value, str) and node.value.value:
            for target in node.targets:
                name = _target_name(target)
                if _is_secret_name(name):
                    found.append((name, node.lineno))
    return found


def test_app_py_has_no_hardcoded_secrets():
    with open(APP_PY, encoding="utf-8") as f:
        assert hardcoded_secrets(f.read()) == []


def test_the_check_catches_the_old_hardcoded_secret_key():
    assert hardcoded_secrets('app.secret_key = "test"') == [("secret_key", 1)]
    assert hardcoded_secrets('app.config["SECRET_KEY"] = "x"') == [("SECRET_KEY", 1)]
    assert hardcoded_secrets('OPENAI_API_KEY = "sk-x"') == [("OPENAI_API_KEY", 1)]
    assert hardcoded_secrets('accessToken = "x"') == [("accessToken", 1)]
    assert hardcoded_secrets('app.secret_key = os.environ["FLASK_SECRET_KEY"]') == []


def test_the_check_ignores_names_that_are_not_secrets():
    assert hardcoded_secrets('keyboard_layout = "US"') == []
    assert hardcoded_secrets('token_type = "Bearer"') == []
    assert hardcoded_secrets('app.config["SESSION_COOKIE_SAMESITE"] = "Lax"') == []
    assert hardcoded_secrets('password_hint = "x"') == []
    assert hardcoded_secrets('API_KEY = ""') == []
