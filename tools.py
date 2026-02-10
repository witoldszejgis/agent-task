"""
Tool definitions and handlers for the agent loop.

Provides python_expression and submit_answer tools with their
corresponding handler functions.
"""

from contextlib import redirect_stdout
from io import StringIO
from typing import Any, TypedDict

from anthropic.types import ToolUnionParam


class PythonExpressionToolResult(TypedDict):
    """Result from python_expression tool execution."""
    result: Any
    error: str | None


class SubmitAnswerToolResult(TypedDict):
    """Result from submit_answer tool execution."""
    answer: Any
    submitted: bool


def python_expression_tool(expression: str) -> PythonExpressionToolResult:
    """
    Tool that evaluates Python expressions using exec.

    Use print(...) to emit output; stdout will be captured and returned.
    This tool allows the model to perform calculations and data manipulation.

    Args:
        expression: Python code to execute

    Returns:
        Dictionary with result (stdout) and error (if any)
    """
    try:
        namespace = {}
        stdout = StringIO()
        with redirect_stdout(stdout):
            exec(expression, namespace, namespace)
        return {"result": stdout.getvalue(), "error": None}
    except KeyboardInterrupt:
        raise
    except Exception as e:
        return {"result": None, "error": str(e)}


def submit_answer_tool(answer: Any) -> SubmitAnswerToolResult:
    """
    Tool for submitting the final answer.

    Args:
        answer: The final answer to submit

    Returns:
        Dictionary with the answer and submission status
    """
    return {"answer": answer, "submitted": True}


def get_tool_definitions() -> list[ToolUnionParam]:
    """
    Get tool definitions for the Anthropic API.

    Returns:
        List of tool definitions in Anthropic API format
    """
    return [
        {
            "name": "python_expression",
            "description": "Evaluates a Python expression",
            "input_schema": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": (
                            "Will be passed to exec(). Use print() to output something. "
                            "Returns stdout."
                        ),
                    }
                },
                "required": ["expression"],
            },
        },
        {
            "name": "submit_answer",
            "description": "Submit the final answer",
            "input_schema": {
                "type": "object",
                "properties": {
                    "answer": {
                        "description": "The final answer to submit"
                    }
                },
                "required": ["answer"],
            },
        },
    ]


def get_tool_handlers() -> dict[str, Any]:
    """
    Get mapping of tool names to handler functions.

    Returns:
        Dictionary mapping tool names to handler functions
    """
    return {
        "python_expression": python_expression_tool,
        "submit_answer": submit_answer_tool,
    }
