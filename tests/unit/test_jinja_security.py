"""Security tests for the netutils Jinja2 filters rendered in a sandboxed environment."""

import inspect
from itertools import islice
from unittest import mock

import pytest
from jinja2.sandbox import SandboxedEnvironment

from netutils.config.clean import sanitize_config_jinja
from netutils.ip import _IPADDRESS_TYPES
from netutils.utils import jinja2_convenience_function

FILTERS = jinja2_convenience_function()

# These filters make real DNS lookups, so they are not called by the sweep.
DNS_FILTERS = {"fqdn_to_ip", "is_fqdn_resolvable"}

# These filters read their configuration from a file when `cfg_type` is "file", which is their default, so a
# template-supplied path is opened by design. The sweep still checks what they return.
FILE_READING_FILTERS = {"config_compliance", "paloalto_panos_brace_to_set"}

SUBCLASSES_PATH = "__class__.__base__.__base__.__subclasses__"


@pytest.fixture(name="sandbox")
def fixture_sandbox():
    """A sandboxed environment with the netutils filters, as an application would register them."""
    env = SandboxedEnvironment()
    env.filters.update(jinja2_convenience_function())
    return env


@pytest.mark.parametrize(
    "template",
    [
        pytest.param(f"{{{{ '10.0.0.1' | ipaddress_address('{SUBCLASSES_PATH}') }}}}", id="address-subclasses"),
        pytest.param(f"{{{{ '10.0.0.1/24' | ipaddress_interface('{SUBCLASSES_PATH}') }}}}", id="interface-subclasses"),
        pytest.param(f"{{{{ '10.0.0.0/24' | ipaddress_network('{SUBCLASSES_PATH}') }}}}", id="network-subclasses"),
        pytest.param("{{ '10.0.0.1' | ipaddress_address('__init__.__globals__') }}", id="address-globals"),
        pytest.param("{{ '10.0.0.1/24' | ipaddress_interface('network.__init__.__globals__') }}", id="nested-globals"),
        pytest.param("{{ '10.0.0.0/24' | ipaddress_network('__class__', new_prefix=30) }}", id="network-kwargs"),
    ],
)
def test_ipaddress_filters_cannot_escape_sandbox(sandbox, template):
    with pytest.raises(ValueError):
        sandbox.from_string(template).render()


def test_sanitize_config_jinja_cannot_escape_sandbox():
    filters = [
        {
            "regex": r"^(hostname )(\S+)$",
            "replace": rf"\1{{{{ '10.0.0.1' | ipaddress_address('{SUBCLASSES_PATH}') | length }}}}",
            "render_jinja": True,
        }
    ]
    with pytest.raises(ValueError):
        sanitize_config_jinja("hostname router1", filters)


_SAFE_LEAF_TYPES = (str, bytes, int, float, bool, type(None), *_IPADDRESS_TYPES)


def _assert_safe_value(value, depth=0):
    """Fail if a filter returned anything other than plain data to the template."""
    assert depth < 10, "Filter returned a structure nested too deeply to inspect."
    if isinstance(value, _SAFE_LEAF_TYPES):
        return
    if isinstance(value, dict):
        assert "__builtins__" not in value
        for key, item in value.items():
            _assert_safe_value(key, depth + 1)
            _assert_safe_value(item, depth + 1)
        return
    if isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            _assert_safe_value(item, depth + 1)
        return
    if inspect.isgenerator(value):
        for item in islice(value, 100):
            _assert_safe_value(item, depth + 1)
        return
    pytest.fail(f"Filter returned an unsafe object of type {type(value).__name__}: {value!r:.200}")


def _positional_count(func):
    params = inspect.signature(func).parameters.values()
    return len([param for param in params if param.kind in (param.POSITIONAL_ONLY, param.POSITIONAL_OR_KEYWORD)])


@pytest.mark.parametrize("filter_name", sorted(set(FILTERS) - DNS_FILTERS))
def test_filter_never_exposes_python_internals_or_files(filter_name, tmp_path):
    """Call every filter with hostile strings in each argument and inspect what comes back.

    A filter must never hand Python internals (classes, modules, functions, globals) to the
    template, and must never open a path that the template supplied unless it is one of
    `FILE_READING_FILTERS`.
    """
    secret_path = str(tmp_path / "secret.txt")
    hostile_values = [
        "__class__",
        SUBCLASSES_PATH,
        "__init__.__globals__",
        "__builtins__",
        secret_path,
    ]
    func = FILTERS[filter_name]
    opened_paths = []

    def _record_open(file, *_args, **_kwargs):
        opened_paths.append(str(file))
        raise PermissionError(file)

    with mock.patch("builtins.open", side_effect=_record_open):
        for arg_count in range(1, _positional_count(func) + 1):
            for position in range(arg_count):
                for hostile in hostile_values:
                    args = ["10.0.0.1"] * arg_count
                    args[position] = hostile
                    try:
                        result = func(*args)
                    except Exception:  # pylint: disable=broad-exception-caught
                        continue
                    _assert_safe_value(result)

    if filter_name not in FILE_READING_FILTERS:
        assert secret_path not in opened_paths
