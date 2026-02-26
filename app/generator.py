import ollama
import json
import re

def get_ai_question(topic="General Knowledge"):
    prompt = f"""
    Generate one trivia question about {topic}.
    Return the response ONLY as a JSON object with these keys:
    "question", "options" (a list of 4 strings), "answer" (the correct string).
    Make it fun and also something that can be educational, mind tickling basically.
    """
    try:
        # Call the model
        response = ollama.generate(model='qwen2.5:0.5b', prompt=prompt)
        
        # 'response' in ollama.generate is a dictionary, the text is in 'response'
        raw_content = response.get('response', '')
        
        if not raw_content:
            raise ValueError("Ollama returned an empty response")

        # Clean up the response (remove markdown code blocks if AI added them)
        clean_content = re.sub(r'```json|```', '', raw_content).strip()
        
        return json.loads(clean_content)
        
    except Exception as e:
        print(f"DEBUGGING AI ERROR: {e}")
        # If it fails, we return a manual Hudson-style question
        return {
            "question": "Which of these is a valid point value in the first half of Hudson Trivia?",
            "options": ["2", "3", "4", "6"],
            "answer": "3"
        }