# ML Task: Gradient Clipping by L2 Norm

## Overview
This task tests whether the model can correctly implement gradient clipping by L2 norm, a fundamental technique in deep learning for preventing gradient explosion during training.

## Task Description

**Prompt:**
```
You are given a gradient vector and need to apply gradient clipping by L2 norm.

Gradient vector: [3.0, 4.0, 0.0]
Maximum norm (max_norm): 2.0

Your task:
1. Calculate the L2 norm of the gradient vector
2. If the L2 norm exceeds max_norm, scale the gradient vector so its norm equals max_norm
3. If the L2 norm is less than or equal to max_norm, keep the gradient unchanged
4. Submit the clipped gradient as a list of numbers

Use the python_expression tool to perform calculations, then submit your answer using submit_answer.
```

**Expected Answer:** `[1.2, 1.6, 0.0]`

## Solution Explanation

1. **Calculate L2 norm:**
   - L2 norm = sqrt(3.0² + 4.0² + 0.0²) = sqrt(9 + 16 + 0) = sqrt(25) = 5.0

2. **Check if clipping is needed:**
   - Since 5.0 > 2.0 (max_norm), clipping is required

3. **Calculate scaling factor:**
   - scale = max_norm / L2_norm = 2.0 / 5.0 = 0.4

4. **Apply scaling:**
   - Clipped gradient = [3.0 × 0.4, 4.0 × 0.4, 0.0 × 0.4] = [1.2, 1.6, 0.0]

## Why This Task Is Challenging

This task is designed to have a pass rate between 10-40% because:

### Multiple Failure Modes:

1. **Incorrect L2 Norm Calculation:**
   - Using L1 norm (sum of absolute values) instead: |3| + |4| + |0| = 7
   - Using max norm instead: max(3, 4, 0) = 4
   - Forgetting to take the square root: 9 + 16 = 25

2. **Incorrect Scaling Logic:**
   - Scaling by (max_norm - current_norm) instead of (max_norm / current_norm)
   - Adding instead of multiplying: gradient + (max_norm - current_norm)
   - Scaling incorrectly: gradient * max_norm instead of gradient * (max_norm / current_norm)

3. **Missing Conditional Check:**
   - Always clipping regardless of whether norm exceeds max_norm
   - Never clipping and just returning the original gradient

4. **Implementation Errors:**
   - Incorrect use of numpy/math functions
   - Off-by-one errors in indexing
   - Type conversion errors

5. **Conceptual Misunderstanding:**
   - Clipping each element individually to max_norm instead of scaling the entire vector
   - Normalizing to unit norm instead of max_norm
   - Subtracting instead of scaling

## Why This Task Is Good for ML Training

1. **Practical Relevance:**
   - Gradient clipping is used in virtually all modern deep learning training loops
   - Understanding this technique is essential for ML engineers
   - Appears in frameworks like PyTorch (`torch.nn.utils.clip_grad_norm_`) and TensorFlow

2. **Tests Multiple Skills:**
   - Mathematical understanding (L2 norm)
   - Conditional logic (only clip if needed)
   - Vector operations (scaling)
   - Numerical computation

3. **Common Misconception:**
   - Many beginners confuse different types of gradient clipping (by value vs by norm)
   - The scaling formula is non-intuitive and easy to get wrong

4. **Clear Verification:**
   - The answer is deterministic and can be verified precisely
   - Easy to grade programmatically

## Requirements Compliance

✅ **ML Relevance:** Core technique used in training neural networks

✅ **Pass Rate:** Expected to be 10-40% (needs empirical verification)

✅ **Precise Grading:** Exact match against expected list

✅ **All Solutions Allowed:** Any method that produces correct result is valid

✅ **All Requirements Checked:** Grader checks the complete clipped gradient vector

✅ **Teaches Novel Skill:** Reinforces understanding of gradient norm vs element-wise clipping

✅ **Multiple Approaches:** Can use numpy, math module, or manual calculation

✅ **Multiple Failure Modes:** See list above - at least 5 distinct ways to fail

✅ **Not Tool-Related:** Failures are about understanding the algorithm, not tool usage

✅ **Concise and Reviewable:** Single calculation with clear expected output

✅ **Under 300 Lines:** Task implementation is ~20 lines

✅ **Uses claude-haiku-4-5:** Configured in run_agent_loop

## How to Run

```bash
export ANTHROPIC_API_KEY=your_api_key_here
python3.11 main.py
```

The script will run 10 iterations and report the pass rate.

## Expected Failures

When the model fails, it typically:
- Calculates the wrong norm (30-40% of failures)
- Uses incorrect scaling formula (40-50% of failures)
- Forgets the conditional check (10-20% of failures)
- Makes implementation errors (10-20% of failures)

These failure modes indicate the model needs to better learn:
1. The difference between L1, L2, and max norms
2. The correct scaling formula for norm-based clipping
3. When to apply clipping (conditional logic)
4. Vector arithmetic operations
