"""
Prompt template for exam analysis.
"""


def get_exam_analysis_prompt(exam_text: str) -> str:
    """
    Generate exam analysis prompt.
    
    Args:
        exam_text: Full text of the exam
        
    Returns:
        Formatted prompt string
    """
    return f"""You are an expert exam analyzer. Analyze the provided exam text and extract key characteristics.

**Your Task**:
1. Identify all question types (e.g., multiple choice, true/false, short answer, essay, fill-in-blank)
2. Calculate the percentage distribution of each question type
3. Assess difficulty levels (easy, medium, hard) and their distribution
4. Identify cognitive levels based on Bloom's Taxonomy:
   - Recall/Knowledge: remembering facts
   - Comprehension: understanding concepts
   - Application: using knowledge in new situations
   - Analysis: breaking down complex topics
5. Note style patterns: tone (formal/casual), question length, specificity, phrasing patterns

**CRITICAL**: Return ONLY valid JSON with this exact structure:
{{
  "question_types": [
    {{"type": "multiple_choice", "percentage": 40}},
    {{"type": "short_answer", "percentage": 30}},
    {{"type": "essay", "percentage": 30}}
  ],
  "difficulty_distribution": {{
    "easy": 20,
    "medium": 50,
    "hard": 30
  }},
  "cognitive_levels": [
    {{"level": "recall", "percentage": 25}},
    {{"level": "comprehension", "percentage": 35}},
    {{"level": "application", "percentage": 30}},
    {{"level": "analysis", "percentage": 10}}
  ],
  "style_notes": "Direct questions, formal academic tone, questions are concise and specific, focuses on definitions and applications..."
}}

**Exam Text**:
{exam_text}

Return ONLY the JSON, no additional text or explanation.
"""


def get_system_prompt() -> str:
    """Get system prompt for exam analysis."""
    return "You are an expert educational assessment analyst. You analyze exams to extract structural patterns and characteristics. Always return valid JSON."
