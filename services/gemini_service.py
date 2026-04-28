import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

def generate_explanation(
    bias_score: float,
    bias_level: str,
    sensitive_col: str,
    target_col: str,
    affected_groups: dict
) -> dict:
    
    groups_str = ", ".join([
        f"{k}: {v*100:.1f}%" 
        for k, v in affected_groups.items()
    ])
    
    prompt = f"""
You are an AI fairness expert. Analyze this bias report:

- Sensitive attribute: {sensitive_col}
- Target/outcome: {target_col}
- Bias score: {bias_score:.3f} ({bias_level})
- Group outcome rates: {groups_str}

Provide a JSON response with exactly these keys:
{{
  "explanation": "2-3 sentences explaining the bias in simple terms for a non-technical person",
  "impact": "1 sentence on real-world impact",
  "suggestions": ["suggestion 1", "suggestion 2", "suggestion 3"]
}}

Return ONLY valid JSON, no markdown, no extra text.
"""
    
    try:
        response = model.generate_content(prompt)
        import json
        result = json.loads(response.text.strip())
        return result
    except Exception as e:
        return {
            "explanation": f"Bias score of {bias_score:.3f} detected in {sensitive_col}. Different groups show unequal outcomes which may indicate systemic discrimination.",
            "impact": "This bias could lead to unfair decisions affecting certain demographic groups.",
            "suggestions": [
                "Collect more representative training data",
                "Apply reweighting to balance group representation",
                "Regularly audit model decisions for fairness"
            ]
        }