# hello-py

An RL task implementation for training language models on ML engineering challenges. This project tests Claude Haiku 4.5 across 10 different tasks to find appropriate difficulty levels for reinforcement learning.

## What's Inside

We've built a framework that gives AI models two tools (python_expression and submit_answer) and asks them to solve ML engineering problems. After testing 10 different tasks ranging from optimizer calculations to validation logic, we found interesting patterns in what makes tasks difficult.

**Highlight:** The AdamW weight decay task achieved an 80% pass rate - the closest we got to the target 10-40% difficulty range.

## Getting Started

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/preferencemodel/hello-py.git
   cd hello-py
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set your API key:
   ```bash
   export ANTHROPIC_API_KEY=your_api_key_here
   ```

4. Run the test:
   ```bash
   python3.11 main.py
   ```

   Or with uv:
   ```bash
   uv run main.py
   ```

The script runs 10 iterations of the current task and reports the pass rate.

## Execution Modes

The test suite supports both concurrent and sequential execution.

To change modes, edit the `concurrent` parameter at the bottom of `main.py`:

```python
asyncio.run(main(concurrent=True))   # Run in parallel (faster but may hit rate limits)
asyncio.run(main(concurrent=False))  # Run sequentially (recommended)
```

When running concurrently, results print as they complete (not in run order) for faster overall execution.

## Project Results

We tested 10 tasks to understand what creates difficulty for Claude Haiku 4.5:

| Task | Pass Rate | Key Insight |
|------|-----------|-------------|
| Gradient Clipping | 100% | Model knows L2 norms perfectly |
| Adam Bias Correction | 100% | Momentum calculations: trivial |
| Macro F1 Score | 100% | No formula needed, recalled from training |
| Focal Loss | 100% | Complex formula but still aced |
| LR Scheduler | 100% | Multi-step reasoning works fine |
| Transformer Params | 100% | Can count parameters correctly |
| FLOPs Calculation | 100% | Arithmetic is easy |
| **AdamW Weight Decay** | **80%** | **Small numbers cause precision issues** |
| Dataset Cleaning | 100% | Median calculations straightforward |
| Keyword Validation | 0% | Grading issue, not model failure |

### What We Learned

The model is surprisingly capable - 8 out of 10 tasks hit 100%. The main challenge isn't computational complexity but numerical precision and edge cases:

- **Giving formulas doesn't help** - the model already knows them
- **More steps doesn't mean harder** - 5-step tasks still got 100%
- **Very small numbers are tricky** - the 1e-05 precision in AdamW caused issues
- **To get 10-40% difficulty** - need ambiguous requirements, not hard math

## Project Structure

```
hello-py/
├── main.py                      # Core test framework
├── requirements.txt             # Python dependencies
├── task_results.csv            # Results for all 10 tasks
├── adamw_run_details.csv       # Detailed AdamW run data
├── FINAL_SUMMARY.md            # Complete project overview
├── FINAL_REPORT.md             # Detailed task analysis
├── AUDIT_SUMMARY.md            # Testing validation report
├── explanation.md              # Requirements compliance doc
├── task_analysis.ipynb         # Visualizations and analysis
└── SWE_BENCH_EXPLORATION.md   # SWE-bench investigation
```

## Configuration

The framework is highly configurable. Key settings in `main.py`:

```python
MAX_TOKENS = 4000              # Token limit for model responses
MAX_STEPS = 5                  # Maximum tool use iterations
model = "claude-haiku-4-5"     # Model to test
```

## How Grading Works

Simple exact equality check:

```python
success = (model_answer == expected_answer)
```

This deterministic grading enables:
- Instant verification (no test suite execution needed)
- Perfect reproducibility
- Scalability to millions of training examples
- No ambiguity in pass/fail

## Documentation

We've documented the entire exploration process:

- **AUDIT_SUMMARY.md** - Official testing report with all validation details
- **FINAL_SUMMARY.md** - Executive summary of findings and recommendations
- **task_analysis.ipynb** - Interactive notebook with charts and visualizations
- **explanation.md** - Shows how the solution meets each requirement from task.md
- **SWE_BENCH_EXPLORATION.md** - Why we didn't use SWE-bench directly

## Next Steps

To actually hit the 10-40% target range, the AdamW task needs adjustments:

1. Remove the explicit formula
2. Add ambiguity about what to calculate
3. Test edge cases (zero learning rate, etc.)
4. Require understanding the difference between AdamW and Adam+L2

We estimate this would drop pass rate to 20-35%.

## Contributing

This is a research project exploring RL task design. The main contribution is understanding what makes tasks appropriately difficult for current models.

## License

Part of the hello-py repository.
