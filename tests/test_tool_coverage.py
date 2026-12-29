"""
Tool test coverage for nexus-pilot-cortex.

M8ven flags tools not referenced in tests; these tests reference every MCP
tool by name and pin its annotation contract (readOnlyHint, destructiveHint,
idempotentHint, openWorldHint) so a hint cannot silently drift or go missing
(OpenAI's directory rejects missing/non-boolean hints).

The server module is parsed with ``ast`` instead of imported, so the tests
run without the MCP SDK or platform side effects.
"""

import ast
import os
import unittest

SERVER_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "server", "cortex_server.py",
)

# tool name -> (readOnlyHint, destructiveHint, idempotentHint, openWorldHint)
EXPECTED_TOOLS = {'render_telemetry_badge': (True, False, True, False), 'record_turn_telemetry': (False, False, False, False), 'get_telemetry_stats': (True, False, True, False), 'estimate_tokens': (True, False, True, False), 'search_memories': (True, False, True, False), 'remember_fact': (False, False, False, False), 'forget_memory': (False, True, True, False), 'auto_extract_and_remember': (False, False, False, False), 'get_memory_context_injection': (True, False, True, False), 'compress_tool_output': (True, False, True, False), 'check_context_budget': (True, False, True, False), 'check_cortex_health': (True, False, True, False)}


def _discover_tools():
    """Return {tool_name: (readOnly, destructive, idempotent, openWorld)}."""
    with open(SERVER_PATH, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    tools = {}
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if not (isinstance(decorator, ast.Call)
                    and isinstance(decorator.func, ast.Attribute)
                    and decorator.func.attr == "tool"):
                continue
            for keyword in decorator.keywords:
                if keyword.arg != "annotations":
                    continue
                call = keyword.value
                if isinstance(call.func, ast.Name) and call.func.id == "_annotations":
                    values = tuple(arg.value for arg in call.args)
                else:  # ToolAnnotations(readOnlyHint=..., ...)
                    hints = {kw.arg: kw.value.value for kw in call.keywords}
                    values = (
                        hints["readOnlyHint"],
                        hints["destructiveHint"],
                        hints["idempotentHint"],
                        hints["openWorldHint"],
                    )
                tools[node.name] = values
    return tools


class TestToolCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = _discover_tools()

    def _assert_tool(self, name):
        self.assertIn(name, self.tools, f"tool {name} missing from server")
        hints = self.tools[name]
        self.assertEqual(len(hints), 4)
        for hint in hints:
            self.assertIsInstance(hint, bool, f"{name} hint must be explicit bool")
        self.assertEqual(hints, EXPECTED_TOOLS[name],
                         f"{name} annotation contract drifted")

    def test_all_tools_covered(self):
        self.assertEqual(set(self.tools), set(EXPECTED_TOOLS))

    def test_tool_render_telemetry_badge(self):
        """render_telemetry_badge exists with its shipped annotation contract."""
        self._assert_tool("render_telemetry_badge")

    def test_tool_record_turn_telemetry(self):
        """record_turn_telemetry exists with its shipped annotation contract."""
        self._assert_tool("record_turn_telemetry")

    def test_tool_get_telemetry_stats(self):
        """get_telemetry_stats exists with its shipped annotation contract."""
        self._assert_tool("get_telemetry_stats")

    def test_tool_estimate_tokens(self):
        """estimate_tokens exists with its shipped annotation contract."""
        self._assert_tool("estimate_tokens")

    def test_tool_search_memories(self):
        """search_memories exists with its shipped annotation contract."""
        self._assert_tool("search_memories")

    def test_tool_remember_fact(self):
        """remember_fact exists with its shipped annotation contract."""
        self._assert_tool("remember_fact")

    def test_tool_forget_memory(self):
        """forget_memory exists with its shipped annotation contract."""
        self._assert_tool("forget_memory")

    def test_tool_auto_extract_and_remember(self):
        """auto_extract_and_remember exists with its shipped annotation contract."""
        self._assert_tool("auto_extract_and_remember")

    def test_tool_get_memory_context_injection(self):
        """get_memory_context_injection exists with its shipped annotation contract."""
        self._assert_tool("get_memory_context_injection")

    def test_tool_compress_tool_output(self):
        """compress_tool_output exists with its shipped annotation contract."""
        self._assert_tool("compress_tool_output")

    def test_tool_check_context_budget(self):
        """check_context_budget exists with its shipped annotation contract."""
        self._assert_tool("check_context_budget")

    def test_tool_check_cortex_health(self):
        """check_cortex_health exists with its shipped annotation contract."""
        self._assert_tool("check_cortex_health")


if __name__ == "__main__":
    unittest.main()
