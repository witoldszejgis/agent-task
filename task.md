*You have 1 week to complete but feel free to submit earlier. Please time how long it took you for each task. If we decide to work with you we will compensate you for your time on these tasks. To submit, **Fill out the Google Form at [https://forms.gle/LCLLTV3CznPwAVWF9](https://forms.gle/LCLLTV3CznPwAVWF9).***

### Objective

Your objective is to create an RL task for LLM training. An RL task consists of a prompt, along with some tools and data, and a way to verify whether the task has been completed successfully. The task should teach the model a skill useful in the normal work of an ML engineer or researcher. The task should also satisfy the pass-rate requirements. We’ve provided some example tasks below. 

To get started, clone the [repo here](https://github.com/preferencemodel/hello-py). You can follow the setup instructions in the Readme. You’ll need an Anthropic API key. We don’t expect tasks to use more than a few dollars in inference cost.

For inspiration, you can take a look at [SWE\_Bench\_Pro](https://huggingface.co/datasets/ScaleAI/SWE-bench_Pro), which is a collection of realistic software engineering style tasks.

### Requirements

* The task should resemble the kinds of things an ML engineer or ML researcher might do  
* For each task the model must succeed between 10% and 40% of the time. You can measure this by running a task against the model at least 10 times and averaging.  
* The prompt must precisely encapsulate what’s verified by the grading function.  
* Every possible correct solution should be allowed by the grader.  
  * For example, avoid checking for exact match against a string of code when other solutions exist.  
* Every requirement contained in the prompt should be checked.  
  * For example, if the prompt asks for a dataset filtered by a certain criteria, it should be very difficult to guess the correct answer without having correctly performed filtering.  
* The task should teach the model something interesting and novel, or address a general weakness in the model.  
* There should be multiple approaches to solving the task, and the model should fail the task for a variety of reasons, and not just one reason. In your documentation, make sure to explain the ways in which the model fails at your task, when it fails.  
* The model shouldn’t fail for task-unrelated reasons like not being good at using the tools it’s given. You may need to modify the tools so that they’re suitable for the model  
  * Make sure the task is not failing due to too few MAX\_STEPS or MAX\_TOKENS. A good task fails because the model is missing some capability, knowledge, or understanding, not due to constrained resources.  
* The task should be concise and easy to review by a human. Using AI is fine, but make sure its output is relevant and not too verbose.  
  * The prompt should not have any extra information or hints unless absolutely necessary to achieve the required pass rate.  
* Good submissions can be written with less than 300 lines of code (task instructions, grading, maybe a custom tool, maybe a script to download a dataset).  
* The task should be run with claude-haiku-4-5.

### Example Task Ideas

(Your task doesn’t have to be any of these\! This is just for illustrative purposes)

* Implement a technique from an ML paper  
* Ask the model to write a CUDA kernel  
* Ask the model to clean a dataset