"""
Configuration and task management module.

Handles loading tasks from tasks.json and selecting tasks for testing.
"""

import json
from pathlib import Path
from typing import Any


class Task:
    """Represents a single RL task."""

    def __init__(self, task_data: dict[str, Any]):
        """
        Initialize task from dictionary.

        Args:
            task_data: Dictionary containing task configuration
        """
        self.id = task_data["id"]
        self.name = task_data["name"]
        self.difficulty = task_data["difficulty"]
        self.type = task_data["type"]
        self.pass_rate_observed = task_data.get("pass_rate_observed", None)
        self.prompt = task_data["prompt"]
        self.expected_answer = task_data["expected_answer"]
        self.tags = task_data.get("tags", [])
        self.note = task_data.get("note", None)

    def __repr__(self) -> str:
        """String representation of task."""
        return f"Task({self.id}, {self.name}, {self.difficulty})"


class TaskConfig:
    """Manages loading and selecting tasks."""

    def __init__(self, config_path: str = "tasks.json"):
        """
        Initialize task configuration.

        Args:
            config_path: Path to tasks.json file
        """
        self.config_path = Path(config_path)
        self.tasks: dict[str, Task] = {}
        self.metadata: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load tasks from JSON configuration file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Task configuration not found: {self.config_path}")

        with open(self.config_path) as f:
            data = json.load(f)

        # Load metadata
        self.metadata = data.get("metadata", {})

        # Load tasks
        for task_data in data.get("tasks", []):
            task = Task(task_data)
            self.tasks[task.id] = task

    def get_task(self, task_id: str) -> Task:
        """
        Get task by ID.

        Args:
            task_id: Task identifier

        Returns:
            Task object

        Raises:
            KeyError: If task ID not found
        """
        if task_id not in self.tasks:
            available = ", ".join(self.tasks.keys())
            raise KeyError(f"Task '{task_id}' not found. Available: {available}")

        return self.tasks[task_id]

    def list_tasks(self) -> list[Task]:
        """
        Get list of all tasks.

        Returns:
            List of Task objects
        """
        return list(self.tasks.values())

    def get_tasks_by_tag(self, tag: str) -> list[Task]:
        """
        Get tasks with a specific tag.

        Args:
            tag: Tag to filter by

        Returns:
            List of matching tasks
        """
        return [task for task in self.tasks.values() if tag in task.tags]

    def get_featured_task(self) -> Task | None:
        """
        Get the featured task (tagged with 'featured').

        Returns:
            Featured task or None if not found
        """
        featured = self.get_tasks_by_tag("featured")
        return featured[0] if featured else None

    def get_closest_to_target(self) -> Task | None:
        """
        Get task closest to target pass rate range.

        Returns:
            Task with pass rate closest to 10-40% range, or None
        """
        target_mid = 0.25  # Middle of 10-40% range
        tasks_with_rate = [
            task for task in self.tasks.values()
            if task.pass_rate_observed is not None
        ]

        if not tasks_with_rate:
            return None

        return min(
            tasks_with_rate,
            key=lambda t: abs(t.pass_rate_observed - target_mid)
        )


class TestConfig:
    """Configuration for test execution."""

    def __init__(
        self,
        max_tokens: int = 4000,
        max_steps: int = 5,
        model: str = "claude-haiku-4-5",
        num_runs: int = 10,
        concurrent: bool = False,
        verbose: bool = False
    ):
        """
        Initialize test configuration.

        Args:
            max_tokens: Maximum tokens per API call
            max_steps: Maximum agent loop iterations
            model: Model identifier
            num_runs: Number of test runs per task
            concurrent: Whether to run tests concurrently
            verbose: Whether to print detailed output
        """
        self.max_tokens = max_tokens
        self.max_steps = max_steps
        self.model = model
        self.num_runs = num_runs
        self.concurrent = concurrent
        self.verbose = verbose
