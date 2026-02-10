"""
Main entry point for RL task testing.

Refactored to use modular components:
- config.py: Task management and configuration
- tools.py: Tool definitions and handlers
- grader.py: Grading and results calculation
- Agent loop: Kept in this file for core logic

Usage:
    python3.11 main.py                    # Run default task (featured)
    python3.11 main.py --task adamw_weight_decay  # Run specific task
    python3.11 main.py --list             # List all tasks
"""

import argparse
import asyncio
import json
from typing import Any

from anthropic import AsyncAnthropic
from anthropic.types import MessageParam, ToolUnionParam

from config import Task, TaskConfig, TestConfig
from grader import Grader, PassRateCalculator
from tools import get_tool_definitions, get_tool_handlers


async def run_agent_loop(
    prompt: str,
    tools: list[ToolUnionParam],
    tool_handlers: dict[str, Any],
    max_tokens: int,
    max_steps: int,
    model: str,
    verbose: bool = False,
) -> Any | None:
    """
    Run agent loop with given prompt and tools.

    This is the core logic that hasn't changed - models still get the same
    tools and execute the same way. We've just modularized everything around it.

    Args:
        prompt: Task prompt for the agent
        tools: Tool definitions for Anthropic API
        tool_handlers: Mapping of tool names to handler functions
        max_tokens: Maximum tokens per API call
        max_steps: Maximum loop iterations
        model: Model identifier
        verbose: Whether to print detailed output

    Returns:
        Submitted answer or None if no answer submitted
    """
    client = AsyncAnthropic()
    messages: list[MessageParam] = [{"role": "user", "content": prompt}]

    for step in range(max_steps):
        if verbose:
            print(f"\n=== Step {step + 1}/{max_steps} ===")

        response = await client.messages.create(
            model=model, max_tokens=max_tokens, tools=tools, messages=messages
        )

        assert response.stop_reason in ["max_tokens", "tool_use", "end_turn"], (
            f"unsupported stop_reason {response.stop_reason}"
        )

        if response.stop_reason == "max_tokens":
            print(
                f"Model reached max_tokens limit {max_tokens}. Increase "
                "MAX_TOKENS or simplify your task."
            )

        # Track tool usage and results
        has_tool_use = False
        tool_results = []
        submitted_answer = None

        # Process response content
        for content in response.content:
            if content.type == "text":
                if verbose:
                    print(f"Assistant: {content.text}")

            elif content.type == "tool_use":
                has_tool_use = True
                tool_name = content.name

                if tool_name in tool_handlers:
                    if verbose:
                        print(f"Using tool: {tool_name}")

                    handler = tool_handlers[tool_name]
                    tool_input = content.input

                    # Handle different tools
                    if tool_name == "python_expression":
                        assert isinstance(tool_input, dict) and "expression" in tool_input
                        if verbose:
                            print("\nInput:")
                            print("```")
                            for line in tool_input["expression"].split("\n"):
                                print(f"{line}")
                            print("```")
                        result = handler(tool_input["expression"])
                        if verbose:
                            print("\nOutput:")
                            print("```")
                            print(result)
                            print("```")

                    elif tool_name == "submit_answer":
                        assert isinstance(tool_input, dict) and "answer" in tool_input
                        result = handler(tool_input["answer"])
                        submitted_answer = result["answer"]

                    else:
                        result = (
                            handler(**tool_input)
                            if isinstance(tool_input, dict)
                            else handler(tool_input)
                        )

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": content.id,
                        "content": json.dumps(result),
                    })

        # Continue conversation if tools were used
        if has_tool_use:
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

            # Return if answer was submitted
            if submitted_answer is not None:
                if verbose:
                    print(f"\nAgent submitted answer: {submitted_answer}")
                return submitted_answer
        else:
            if verbose:
                print("\nNo tool use in response, ending loop.")
            break

    if verbose:
        print(f"\nReached maximum steps ({max_steps}) without submitting answer.")
    return None


async def run_single_test(
    run_id: int,
    task: Task,
    test_config: TestConfig,
    tools: list[ToolUnionParam],
    tool_handlers: dict[str, Any],
    grader: Grader,
) -> tuple[int, bool, Any]:
    """
    Run a single test iteration.

    Args:
        run_id: Test run number
        task: Task to test
        test_config: Test configuration
        tools: Tool definitions
        tool_handlers: Tool handler mapping
        grader: Grader instance

    Returns:
        Tuple of (run_id, success, model_answer)
    """
    if test_config.verbose:
        print(f"\n\n{'=' * 20} RUN {run_id}/{test_config.num_runs} {'=' * 20}")

    result = await run_agent_loop(
        prompt=task.prompt,
        tools=tools,
        tool_handlers=tool_handlers,
        max_tokens=test_config.max_tokens,
        max_steps=test_config.max_steps,
        model=test_config.model,
        verbose=test_config.verbose,
    )

    success = grader.grade(result, task.expected_answer)
    print(grader.format_result(run_id, success, result, task.expected_answer))

    return run_id, success, result


async def run_task_tests(
    task: Task,
    test_config: TestConfig,
) -> dict[str, Any]:
    """
    Run multiple test iterations for a task.

    Args:
        task: Task to test
        test_config: Test configuration

    Returns:
        Dictionary with test results and statistics
    """
    tools = get_tool_definitions()
    tool_handlers = get_tool_handlers()
    grader = Grader()

    print(f"\n{'=' * 60}")
    print(f"Testing Task: {task.name}")
    print(f"ID: {task.id}")
    print(f"Difficulty: {task.difficulty}")
    print(f"Expected Type: {task.type}")
    if task.note:
        print(f"Note: {task.note}")
    print(f"{'=' * 60}")
    print(f"Running {test_config.num_runs} test iterations...")
    print(f"{'=' * 60}\n")

    # Create test tasks
    test_tasks = [
        run_single_test(
            run_id=i + 1,
            task=task,
            test_config=test_config,
            tools=tools,
            tool_handlers=tool_handlers,
            grader=grader,
        )
        for i in range(test_config.num_runs)
    ]

    # Run concurrently or sequentially
    if test_config.concurrent:
        results = []
        for coro in asyncio.as_completed(test_tasks):
            result = await coro
            results.append(result)
    else:
        results = []
        for test_task in test_tasks:
            result = await test_task
            results.append(result)

    # Calculate and display statistics
    calculator = PassRateCalculator()
    stats = calculator.calculate(results)
    calculator.display(stats)

    return {
        "task": task,
        "results": results,
        "stats": stats,
    }


def list_available_tasks(task_config: TaskConfig) -> None:
    """
    Display list of available tasks.

    Args:
        task_config: Task configuration
    """
    tasks = task_config.list_tasks()

    print("\nAvailable Tasks:")
    print("=" * 80)
    print(f"{'ID':<25} {'Name':<30} {'Difficulty':<12} {'Pass Rate'}")
    print("=" * 80)

    for task in tasks:
        pass_rate_str = f"{task.pass_rate_observed:.0%}" if task.pass_rate_observed is not None else "N/A"
        print(f"{task.id:<25} {task.name:<30} {task.difficulty:<12} {pass_rate_str}")

    print("=" * 80)

    # Show metadata
    print(f"\nTotal Tasks: {task_config.metadata.get('total_tasks', len(tasks))}")
    print(f"Average Pass Rate: {task_config.metadata.get('average_pass_rate', 0):.1%}")
    print(f"Target Range: {task_config.metadata.get('target_pass_rate', [0.10, 0.40])}")
    print(f"Closest to Target: {task_config.metadata.get('closest_task', 'N/A')}")


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Run RL task tests")
    parser.add_argument(
        "--task",
        type=str,
        help="Task ID to run (default: featured task)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available tasks",
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=10,
        help="Number of test runs (default: 10)",
    )
    parser.add_argument(
        "--concurrent",
        action="store_true",
        help="Run tests concurrently (may hit rate limits)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed output for each run",
    )

    args = parser.parse_args()

    # Load task configuration
    task_config = TaskConfig("tasks.json")

    # Handle list command
    if args.list:
        list_available_tasks(task_config)
        return

    # Select task
    if args.task:
        task = task_config.get_task(args.task)
    else:
        # Default to featured task
        task = task_config.get_featured_task()
        if not task:
            # Fallback to closest to target
            task = task_config.get_closest_to_target()
        if not task:
            print("No task specified and no featured task found.")
            print("Use --task <task_id> or --list to see available tasks.")
            return

    # Configure testing
    test_config = TestConfig(
        max_tokens=4000,
        max_steps=5,
        model="claude-haiku-4-5",
        num_runs=args.runs,
        concurrent=args.concurrent,
        verbose=args.verbose,
    )

    # Run tests
    await run_task_tests(task, test_config)


if __name__ == "__main__":
    asyncio.run(main())
