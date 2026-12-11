import inspect

from regintel.tools import TOOL_LABELS, TOOLS


def test_every_tool_has_label_and_docs():
    assert set(TOOLS) == set(TOOL_LABELS)
    for name, fn in TOOLS.items():
        # Gemini reads each tool's docstring to decide when to use it, so it must exist.
        assert fn.__doc__ and "Args:" in fn.__doc__, name
        assert inspect.signature(fn).parameters, name
