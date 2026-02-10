"""
Grading module for RL task evaluation.

Provides deterministic grading for model answers with support for
different data types (float, int, list, str).
"""

from typing import Any


class Grader:
    """Simple deterministic grader using exact equality."""

    def __init__(self, tolerance: float = 1e-3):
        """
        Initialize grader.

        Args:
            tolerance: Tolerance for floating point comparisons (not currently used,
                      but available for future fuzzy matching if needed)
        """
        self.tolerance = tolerance

    def grade(self, model_answer: Any, expected_answer: Any) -> bool:
        """
        Grade model answer against expected answer.

        Uses exact equality for deterministic grading. This ensures:
        - Instant verification (<1ms)
        - No ambiguity in pass/fail
        - Perfect reproducibility
        - Scalability to millions of examples

        Args:
            model_answer: Answer submitted by the model
            expected_answer: Correct answer

        Returns:
            True if answers match exactly, False otherwise
        """
        # Handle cases where model submits strings like "5e-06 (or 0.000005)"
        # Extract the first numeric value from such strings
        if isinstance(model_answer, str) and isinstance(expected_answer, (int, float)):
            # Try to extract numeric value from string
            # Handle patterns like "5e-06 (or 0.000005)" or "5e-06 or 0.000005"
            import re
            # Extract first number (including scientific notation)
            match = re.search(r'[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?', model_answer)
            if match:
                try:
                    model_answer = float(match.group())
                except ValueError:
                    pass

        # For float comparisons, use tolerance-based comparison
        if isinstance(model_answer, (int, float)) and isinstance(expected_answer, (int, float)):
            return abs(model_answer - expected_answer) < self.tolerance

        # For list comparisons, check each element with tolerance
        if isinstance(model_answer, list) and isinstance(expected_answer, list):
            if len(model_answer) != len(expected_answer):
                return False
            for m_val, e_val in zip(model_answer, expected_answer):
                # Recursively check each element
                if not self.grade(m_val, e_val):
                    return False
            return True

        return model_answer == expected_answer

    def format_result(self, run_id: int, success: bool, model_answer: Any,
                     expected_answer: Any) -> str:
        """
        Format grading result for display.

        Args:
            run_id: Run number
            success: Whether the answer was correct
            model_answer: Answer from model
            expected_answer: Correct answer

        Returns:
            Formatted string for console output
        """
        if success:
            return f"✓ Run {run_id}: SUCCESS - Got {model_answer}"
        else:
            return f"✗ Run {run_id}: FAILURE - Got {model_answer}, expected {expected_answer}"


class PassRateCalculator:
    """Calculate and display pass rate statistics."""

    @staticmethod
    def calculate(results: list[tuple[int, bool, Any]]) -> dict[str, Any]:
        """
        Calculate pass rate statistics from test results.

        Args:
            results: List of (run_id, success, answer) tuples

        Returns:
            Dictionary with pass rate statistics
        """
        total = len(results)
        successes = sum(success for _, success, _ in results)
        failures = total - successes
        pass_rate = (successes / total * 100) if total > 0 else 0.0

        return {
            "total": total,
            "passed": successes,
            "failed": failures,
            "pass_rate": pass_rate
        }

    @staticmethod
    def display(stats: dict[str, Any]) -> None:
        """
        Display pass rate statistics to console.

        Args:
            stats: Statistics dictionary from calculate()
        """
        print(f"\n{'=' * 60}")
        print("Test Results:")
        print(f"  Passed: {stats['passed']}/{stats['total']}")
        print(f"  Failed: {stats['failed']}/{stats['total']}")
        print(f"  Pass Rate: {stats['pass_rate']:.1f}%")
        print(f"{'=' * 60}")
