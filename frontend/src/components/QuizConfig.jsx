/**
 * Quiz configuration component with source selection
 */
import React, { useState, useEffect } from 'react';
import { generateQuiz } from '../api/client';

const API_BASE = 'http://localhost:8000';

export default function QuizConfig({ onQuizGenerated, refreshKey }) {
    const [config, setConfig] = useState({
        num_questions: 5,
        difficulty: '',
        question_type: '',
        query: '',
        exam_id: '',
        textbook_id: ''
    });
    const [generating, setGenerating] = useState(false);
    const [error, setError] = useState(null);
    const [exams, setExams] = useState([]);
    const [textbooks, setTextbooks] = useState([]);

    // Reload sources when component mounts OR when refreshKey changes
    useEffect(() => {
        loadSources();
    }, [refreshKey]);

    const loadSources = async () => {
        try {
            const examsRes = await fetch(`${API_BASE}/api/exam/list`);
            const examsData = await examsRes.json();
            setExams(examsData.exams || []);

            const textbooksRes = await fetch(`${API_BASE}/api/textbook/list`);
            const textbooksData = await textbooksRes.json();
            setTextbooks(textbooksData.textbooks || []);
        } catch (err) {
            console.error('Failed to load sources:', err);
        }
    };

    const handleGenerate = async () => {
        setGenerating(true);
        setError(null);

        try {
            // Build request with source IDs
            const requestBody = {
                num_questions: config.num_questions,
                ...(config.difficulty && { difficulty: config.difficulty }),
                ...(config.question_type && { question_type: config.question_type }),
                ...(config.query && { query: config.query }),
                ...(config.exam_id && { exam_id: config.exam_id }),
                ...(config.textbook_id && { textbook_id: config.textbook_id })
            };

            const response = await fetch(`${API_BASE}/api/quiz/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(requestBody)
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Generation failed');
            }

            const result = await response.json();
            onQuizGenerated && onQuizGenerated(result);
        } catch (err) {
            setError(err.message || 'Quiz generation failed');
        } finally {
            setGenerating(false);
        }
    };

    return (
        <div className="config-card">
            <h2>⚙️ Quiz Configuration</h2>

            {/* Source Selection */}
            <div className="source-selection">
                <h3>📚 Select Sources</h3>

                <div className="form-group">
                    <label htmlFor="exam-source">Question Style (from exam):</label>
                    <select
                        id="exam-source"
                        value={config.exam_id}
                        onChange={(e) => setConfig({ ...config, exam_id: e.target.value })}
                        disabled={generating}
                    >
                        <option value="">Default Style</option>
                        {exams.map(exam => (
                            <option key={exam.id} value={exam.id}>
                                {exam.name}
                            </option>
                        ))}
                    </select>
                    {exams.length === 0 && (
                        <small className="hint">Upload an exam to use its style</small>
                    )}
                </div>

                <div className="form-group">
                    <label htmlFor="textbook-source">Answer Source (from textbook):</label>
                    <select
                        id="textbook-source"
                        value={config.textbook_id}
                        onChange={(e) => setConfig({ ...config, textbook_id: e.target.value })}
                        disabled={generating}
                    >
                        <option value="">Default Textbook</option>
                        {textbooks.map(tb => (
                            <option key={tb.id} value={tb.id}>
                                {tb.name} ({tb.total_chunks} chunks)
                            </option>
                        ))}
                    </select>
                    {textbooks.length === 0 && (
                        <small className="hint">Upload a textbook first</small>
                    )}
                </div>
            </div>

            <hr className="separator" />

            {/* Quiz Options */}
            <div className="form-group">
                <label htmlFor="num-questions">Number of Questions:</label>
                <input
                    type="number"
                    id="num-questions"
                    min="1"
                    max="50"
                    value={config.num_questions}
                    onChange={(e) => setConfig({ ...config, num_questions: parseInt(e.target.value) })}
                    disabled={generating}
                />
            </div>

            <div className="form-group">
                <label htmlFor="difficulty">Difficulty (optional):</label>
                <select
                    id="difficulty"
                    value={config.difficulty}
                    onChange={(e) => setConfig({ ...config, difficulty: e.target.value })}
                    disabled={generating}
                >
                    <option value="">Any</option>
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                </select>
            </div>

            <div className="form-group">
                <label htmlFor="question-type">Question Type (optional):</label>
                <select
                    id="question-type"
                    value={config.question_type}
                    onChange={(e) => setConfig({ ...config, question_type: e.target.value })}
                    disabled={generating}
                >
                    <option value="">Match Exam Style</option>
                    <option value="multiple_choice">Multiple Choice</option>
                    <option value="true_false">True/False</option>
                    <option value="short_answer">Short Answer</option>
                    <option value="essay">Essay</option>
                </select>
            </div>

            <div className="form-group">
                <label htmlFor="query">Topic Focus (optional):</label>
                <input
                    type="text"
                    id="query"
                    placeholder="e.g., 'Gouraud shading' or leave empty"
                    value={config.query}
                    onChange={(e) => setConfig({ ...config, query: e.target.value })}
                    disabled={generating}
                />
            </div>

            <button
                onClick={handleGenerate}
                disabled={generating}
                className="btn-primary btn-large"
            >
                {generating ? '⏳ Generating Quiz...' : '✨ Generate Quiz'}
            </button>

            {error && (
                <div className="error-message">
                    ❌ {error}
                </div>
            )}
        </div>
    );
}
