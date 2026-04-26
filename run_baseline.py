import os
import time
from google import genai
from human_eval.data import write_jsonl, read_problems

# Initialize the client using your free API key
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def generate_vibe_code(task_prompt):
    # The Phase 1 System Prompt
    system_instruction = (
        "Act as the World's Best Software Engineer. "
        "Task: Write a production-ready Python implementation based on these requirements. "
        "Constraints: Focus on idiomatic Python (PEP 8). Use your best judgment for edge cases "
        "not explicitly mentioned. Ensure the code is functional and clean."
    )
    
    # Call the cloud LLM using the fast, free-tier model
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite-preview',
        contents=task_prompt,
        config={
            "system_instruction": system_instruction, 
            "temperature": 0.0 # 0.0 ensures reproducible research results
        }
    )
    
    # Clean the markdown formatting
    raw_code = response.text.replace("```python", "").replace("```", "").strip()
    
    # HumanEval expects the prompt AND the completion to be combined for evaluation
    return task_prompt + "\n" + raw_code

def main():
    print("Loading HumanEval dataset...")
    problems = read_problems()
    samples = []

    # Iterate through the dataset
    for task_id in problems:
        print(f"Generating vibe code for {task_id}...")
        prompt_text = problems[task_id]["prompt"]
        
        try:
            completion = generate_vibe_code(prompt_text)
            samples.append({"task_id": task_id, "completion": completion})
        except Exception as e:
            print(f"Network or Quota Error on {task_id}: {e}")
            print("Stopping early to save the data generated so far...")
            break # Breaks the loop but still moves down to save the file
            
        # Pause for 4 seconds to respect the free tier rate limit (15 Requests Per Minute)
        time.sleep(4)

    # Write the output to a JSONL file
    write_jsonl("vibe_code_samples.jsonl", samples)
    print("Generation complete! Results saved to vibe_code_samples.jsonl")

if __name__ == "__main__":
    main()