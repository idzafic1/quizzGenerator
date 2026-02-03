"""
Prompt template for quiz generation with RAG.
"""
import json
from typing import List, Optional


def get_quiz_generation_prompt(
    retrieved_chunks: List[dict],
    exam_style: Optional[dict],
    num_questions: int,
    difficulty: Optional[str] = None,
    question_type: Optional[str] = None
) -> str:
    """
    Generate quiz generation prompt with RAG context.
    
    Args:
        retrieved_chunks: List of relevant textbook chunks from vector search
        exam_style: Exam style profile (optional)
        num_questions: Number of questions to generate
        difficulty: Target difficulty level (optional)
        question_type: Target question type (optional)
        
    Returns:
        Formatted prompt string
    """
    # Format retrieved chunks
    chunks_text = "\n\n---\n\n".join([
        f"[Source Chunk {i}]\n{chunk['text']}"
        for i, chunk in enumerate(retrieved_chunks)
    ])
    
    # Format style requirements
    style_requirements = ""
    if exam_style:
        style_json = json.dumps(exam_style, indent=2)
        style_requirements = f"""
**Exam Style Profile** (match this style):
{style_json}

Follow the question type distribution, difficulty levels, and style patterns specified above.
"""
    
    # Format specific requirements
    requirements = []
    requirements.append(f"- Generate exactly {num_questions} question(s)")
    
    if difficulty:
        requirements.append(f"- Difficulty level: {difficulty}")
    
    if question_type:
        requirements.append(f"- Question type: {question_type}")
    elif exam_style and exam_style.get('question_types'):
        # Use style distribution if no specific type requested
        requirements.append("- Question type distribution should match the exam style profile")
    
    requirements_text = "\n".join(requirements)
    
    return f"""You are an experienced exam writer creating quiz questions for students.

**CRITICAL ANTI-HALLUCINATION RULES**:
1. Use ONLY the textbook material provided below as your source
2. Do NOT use any external knowledge or information not in the textbook material
3. If the material doesn't contain enough information for the requested number of questions, generate fewer questions
4. Every question MUST be directly answerable using ONLY the provided textbook chunks
5. In the explanation field, cite which source chunk the answer comes from

**Textbook Material** (THIS IS YOUR ONLY SOURCE):
{chunks_text}

{style_requirements}

**Requirements**:
{requirements_text}

**Output Format** (return ONLY valid JSON array):
[
  {{
    "question": "What is the definition of...?",
    "type": "multiple_choice",
    "difficulty": "medium",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": "Option B",
    "explanation": "According to Source Chunk 0, the definition is... This directly answers the question.",
    "source_chunk_index": 0
  }},
  {{
    "question": "Explain the process of...",
    "type": "short_answer",
    "difficulty": "hard",
    "options": null,
    "correct_answer": "The process involves...",
    "explanation": "Source Chunk 2 describes this process in detail.",
    "source_chunk_index": 2
  }}
]

**Field Definitions**:
- `question`: The question text
- `type`: Question type (multiple_choice, true_false, short_answer, essay, fill_in_blank)
- `difficulty`: easy, medium, or hard
- `options`: Array of options for multiple choice/true-false, null for open-ended
- `correct_answer`: The correct answer
- `explanation`: Explanation citing the source chunk
- `source_chunk_index`: Index of the chunk used (0 to {len(retrieved_chunks)-1})

Generate questions that are clear, educational, and strictly grounded in the provided material.

Return ONLY the JSON array, no additional text.
"""


def get_system_prompt() -> str:
    """Get system prompt for quiz generation."""
    return "You are an expert exam writer. You create educational quiz questions that are strictly grounded in provided source material. You never hallucinate or use external knowledge. Always return valid JSON."
