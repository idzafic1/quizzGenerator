/**
 * Quiz display component with interactive MCQ
 */
import React, { useState } from 'react';
import { regenerateQuestion } from '../api/client';

function QuestionCard({ question, index, onRegenerate }) {
    const [regenerating, setRegenerating] = useState(false);
    const [selectedIndex, setSelectedIndex] = useState(null);
    const [showExplanation, setShowExplanation] = useState(false);

    const handleRegenerate = async () => {
        setRegenerating(true);
        setSelectedIndex(null);
        setShowExplanation(false);
        try {
            await onRegenerate(index);
        } finally {
            setRegenerating(false);
        }
    };

    const handleOptionClick = (optionIndex) => {
        if (selectedIndex !== null) return; // Already answered
        setSelectedIndex(optionIndex);
    };

    // Find the correct answer index
    const getCorrectIndex = () => {
        if (!question.options || !question.correct_answer) return -1;

        const correctAnswer = question.correct_answer.trim();

        // Method 1: Direct text match (case-insensitive, trimmed)
        for (let i = 0; i < question.options.length; i++) {
            const option = question.options[i].trim();
            // Remove leading letter like "A) " or "A. " if present
            const optionText = option.replace(/^[A-Da-d][\.\)]\s*/, '').trim();
            const correctText = correctAnswer.replace(/^[A-Da-d][\.\)]\s*/, '').trim();

            if (optionText.toLowerCase() === correctText.toLowerCase()) {
                return i;
            }
        }

        // Method 2: Check if correct answer is just a letter (A, B, C, D)
        const letterMatch = correctAnswer.match(/^([A-Da-d])[\.\)]?\s*$/);
        if (letterMatch) {
            const letterIndex = letterMatch[1].toUpperCase().charCodeAt(0) - 65;
            if (letterIndex >= 0 && letterIndex < question.options.length) {
                return letterIndex;
            }
        }

        // Method 3: Check if correct answer starts with letter that indicates position
        const startsWithLetter = correctAnswer.match(/^([A-Da-d])[\.\)]\s+(.+)/);
        if (startsWithLetter) {
            const letterIndex = startsWithLetter[1].toUpperCase().charCodeAt(0) - 65;
            if (letterIndex >= 0 && letterIndex < question.options.length) {
                return letterIndex;
            }
        }

        // Method 4: Partial match - if correct answer is contained in an option
        for (let i = 0; i < question.options.length; i++) {
            const option = question.options[i].toLowerCase();
            if (option.includes(correctAnswer.toLowerCase())) {
                return i;
            }
        }

        return -1; // No match found
    };

    const correctIndex = getCorrectIndex();

    const getOptionClass = (optionIndex) => {
        if (selectedIndex === null) return 'option-item option-clickable';

        const isThisCorrect = optionIndex === correctIndex;
        const isThisSelected = optionIndex === selectedIndex;

        if (isThisSelected && isThisCorrect) {
            return 'option-item option-correct';
        }
        if (isThisSelected && !isThisCorrect) {
            return 'option-item option-wrong';
        }
        if (isThisCorrect) {
            return 'option-item option-correct-hint';
        }
        return 'option-item option-disabled';
    };

    const hasAnswered = selectedIndex !== null;
    const answeredCorrectly = hasAnswered && selectedIndex === correctIndex;

    return (
        <div className="question-card">
            <div className="question-header">
                <h3>Question {index + 1}</h3>
                <div className="question-meta">
                    <span className="badge badge-type">{question.type?.replace('_', ' ')}</span>
                    <span className={`badge badge-difficulty badge-${question.difficulty}`}>
                        {question.difficulty}
                    </span>
                    {hasAnswered && (
                        <span className={`badge ${answeredCorrectly ? 'badge-correct' : 'badge-wrong'}`}>
                            {answeredCorrectly ? '✓ Correct' : '✗ Wrong'}
                        </span>
                    )}
                </div>
            </div>

            <div className="question-content">
                <p className="question-text">{question.question}</p>

                {question.options && (
                    <ul className="options-list">
                        {question.options.map((option, idx) => (
                            <li
                                key={idx}
                                className={getOptionClass(idx)}
                                onClick={() => handleOptionClick(idx)}
                            >
                                <span className="option-letter">{String.fromCharCode(65 + idx)}</span>
                                <span className="option-text">{option.replace(/^[A-Da-d][\.\)]\s*/, '')}</span>
                                {selectedIndex !== null && idx === correctIndex && (
                                    <span className="option-check">✓</span>
                                )}
                                {selectedIndex === idx && idx !== correctIndex && (
                                    <span className="option-cross">✗</span>
                                )}
                            </li>
                        ))}
                    </ul>
                )}

                {/* For non-MCQ questions, show traditional answer reveal */}
                {!question.options && (
                    <div className="question-actions">
                        <button
                            onClick={() => setShowExplanation(!showExplanation)}
                            className="btn-secondary"
                        >
                            {showExplanation ? '🙈 Hide Answer' : '👁️ Show Answer'}
                        </button>
                    </div>
                )}
            </div>

            {/* Source Provenance Info */}
            {question.source_info && (
                <div className="source-info">
                    <span>📝 Style: <span className="source-badge">{question.source_info.style_from}</span></span>
                    <span>📚 Content: <span className="source-badge">{question.source_info.content_from}</span></span>
                </div>
            )}

            {/* Show explanation after answering MCQ or revealing for non-MCQ */}
            {(hasAnswered || showExplanation) && (
                <div className="answer-section">
                    <div className="answer-box">
                        <strong>✅ Correct Answer:</strong>
                        <p>{question.correct_answer}</p>
                    </div>
                    <div className="explanation-box">
                        <strong>💡 Explanation:</strong>
                        <p>{question.explanation}</p>
                    </div>
                </div>
            )}

            <div className="question-footer">
                <button
                    onClick={handleRegenerate}
                    disabled={regenerating}
                    className="btn-secondary"
                >
                    {regenerating ? '⏳ Regenerating...' : '🔄 Regenerate'}
                </button>
                {hasAnswered && (
                    <button
                        onClick={() => {
                            setSelectedIndex(null);
                            setShowExplanation(false);
                        }}
                        className="btn-secondary"
                    >
                        🔄 Try Again
                    </button>
                )}
            </div>
        </div>
    );
}

export default function QuizDisplay({ quiz, onQuestionRegenerate }) {
    if (!quiz || !quiz.questions || quiz.questions.length === 0) {
        return null;
    }

    const handleRegenerate = async (questionIndex) => {
        const question = quiz.questions[questionIndex];
        const config = {
            difficulty: question.difficulty,
            question_type: question.type,
            query: null
        };

        try {
            const result = await regenerateQuestion(config);
            onQuestionRegenerate(questionIndex, result.question);
        } catch (err) {
            console.error('Regeneration failed:', err);
            alert('Failed to regenerate question');
        }
    };

    return (
        <div className="quiz-display">
            <div className="quiz-header">
                <h2>📋 Generated Quiz</h2>
                <div className="quiz-meta">
                    <span>{quiz.questions.length} questions</span>
                    {quiz.sources && (
                        <>
                            {quiz.sources.exam?.style_applied && (
                                <span className="badge badge-success">✓ {quiz.sources.exam.name}</span>
                            )}
                            {quiz.sources.textbook && (
                                <span className="badge badge-type">📚 {quiz.sources.textbook.name}</span>
                            )}
                        </>
                    )}
                </div>
            </div>

            <div className="quiz-instructions">
                <p>💡 <strong>Click on an answer</strong> to check if it's correct!</p>
            </div>

            <div className="questions-container">
                {quiz.questions.map((question, idx) => (
                    <QuestionCard
                        key={idx}
                        question={question}
                        index={idx}
                        onRegenerate={handleRegenerate}
                    />
                ))}
            </div>
        </div>
    );
}
