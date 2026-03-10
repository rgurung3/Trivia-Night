import ollama
import json
import re

def get_ai_question(topic="General Knowledge"):
    prompt = f"""
    Act as a professional Trivia Master. 
    Generate a challenging but fun trivia question about {topic}.
    Rules:
    1. No simple math questions.
    2. Provide 4 distinct options.
    3. Ensure the 'answer' matches one of the options exactly.
    4. If the topic is 'General', vary the subjects (History, Science, Music).
    Output ONLY JSON:
    {{ "question": "...", "options": ["...", "...", "...", "..."], "answer": "..." }}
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