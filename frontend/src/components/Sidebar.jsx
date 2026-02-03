/**
 * Sidebar component with source management
 */
import React, { useState, useEffect } from 'react';
import './Sidebar.css';

const API_BASE = 'http://localhost:8000';

function Sidebar({ isOpen, onClose, onLoadQuiz }) {
    const [status, setStatus] = useState(null);
    const [history, setHistory] = useState([]);
    const [exams, setExams] = useState([]);
    const [textbooks, setTextbooks] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState('sources');

    useEffect(() => {
        if (isOpen) {
            loadData();
        }
    }, [isOpen]);

    const loadData = async () => {
        setLoading(true);
        try {
            const statusRes = await fetch(`${API_BASE}/api/history/status`);
            const statusData = await statusRes.json();
            setStatus(statusData);

            const historyRes = await fetch(`${API_BASE}/api/history/quizzes`);
            const historyData = await historyRes.json();
            setHistory(historyData.quizzes || []);

            const examsRes = await fetch(`${API_BASE}/api/exam/list`);
            const examsData = await examsRes.json();
            setExams(examsData.exams || []);

            const textbooksRes = await fetch(`${API_BASE}/api/textbook/list`);
            const textbooksData = await textbooksRes.json();
            setTextbooks(textbooksData.textbooks || []);
        } catch (err) {
            console.error('Failed to load data:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleDeleteExam = async (examId) => {
        if (!confirm('Delete this exam?')) return;
        try {
            await fetch(`${API_BASE}/api/exam/${examId}`, { method: 'DELETE' });
            setExams(exams.filter(e => e.id !== examId));
        } catch (err) {
            alert('Failed to delete exam');
        }
    };

    const handleDeleteTextbook = async (tbId) => {
        if (!confirm('Delete this textbook?')) return;
        try {
            await fetch(`${API_BASE}/api/textbook/${tbId}`, { method: 'DELETE' });
            setTextbooks(textbooks.filter(t => t.id !== tbId));
        } catch (err) {
            alert('Failed to delete textbook');
        }
    };

    const handleDeleteQuiz = async (quizId) => {
        if (!confirm('Delete this quiz?')) return;
        try {
            await fetch(`${API_BASE}/api/history/quizzes/${quizId}`, { method: 'DELETE' });
            setHistory(history.filter(q => q.id !== quizId));
        } catch (err) {
            alert('Failed to delete quiz');
        }
    };

    const formatDate = (isoString) => {
        return new Date(isoString).toLocaleString();
    };

    return (
        <>
            <div
                className={`sidebar-overlay ${isOpen ? 'open' : ''}`}
                onClick={onClose}
            />

            <div className={`sidebar ${isOpen ? 'open' : ''}`}>
                <div className="sidebar-header">
                    <h2>📊 Dashboard</h2>
                    <button className="sidebar-close" onClick={onClose}>×</button>
                </div>

                <div className="sidebar-tabs">
                    <button
                        className={`sidebar-tab ${activeTab === 'sources' ? 'active' : ''}`}
                        onClick={() => setActiveTab('sources')}
                    >
                        📚 Sources
                    </button>
                    <button
                        className={`sidebar-tab ${activeTab === 'history' ? 'active' : ''}`}
                        onClick={() => setActiveTab('history')}
                    >
                        📜 History ({history.length})
                    </button>
                </div>

                <div className="sidebar-content">
                    {loading ? (
                        <div className="sidebar-loading">Loading...</div>
                    ) : (
                        <>
                            {activeTab === 'sources' && (
                                <div className="sources-panel">
                                    {/* Exams Section */}
                                    <div className="source-section">
                                        <h3>📝 Uploaded Exams</h3>
                                        {exams.length === 0 ? (
                                            <p className="empty-hint">No exams uploaded yet</p>
                                        ) : (
                                            <div className="source-list">
                                                {exams.map(exam => (
                                                    <div key={exam.id} className="source-item">
                                                        <div className="source-main">
                                                            <strong>{exam.name}</strong>
                                                            <small>{formatDate(exam.upload_date)}</small>
                                                        </div>
                                                        <button
                                                            className="delete-btn"
                                                            onClick={() => handleDeleteExam(exam.id)}
                                                        >
                                                            🗑️
                                                        </button>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>

                                    {/* Textbooks Section */}
                                    <div className="source-section">
                                        <h3>📖 Uploaded Textbooks</h3>
                                        {textbooks.length === 0 ? (
                                            <p className="empty-hint">No textbooks uploaded yet</p>
                                        ) : (
                                            <div className="source-list">
                                                {textbooks.map(tb => (
                                                    <div key={tb.id} className="source-item">
                                                        <div className="source-main">
                                                            <strong>{tb.name}</strong>
                                                            <span>{tb.total_chunks} chunks</span>
                                                            <small>{formatDate(tb.upload_date)}</small>
                                                        </div>
                                                        <button
                                                            className="delete-btn"
                                                            onClick={() => handleDeleteTextbook(tb.id)}
                                                        >
                                                            🗑️
                                                        </button>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}

                            {activeTab === 'history' && (
                                <div className="history-panel">
                                    {history.length === 0 ? (
                                        <div className="empty-state">
                                            <p>No quizzes generated yet.</p>
                                        </div>
                                    ) : (
                                        <div className="history-list">
                                            {history.map(quiz => (
                                                <div key={quiz.id} className="history-item">
                                                    <div className="history-main">
                                                        <strong>Quiz #{quiz.id}</strong>
                                                        <span>{quiz.num_questions} questions</span>
                                                        <small>{formatDate(quiz.created_at)}</small>
                                                    </div>
                                                    <div className="history-actions">
                                                        <button
                                                            className="load-btn"
                                                            onClick={() => {
                                                                onLoadQuiz(quiz);
                                                                onClose();
                                                            }}
                                                        >
                                                            Load
                                                        </button>
                                                        <button
                                                            className="delete-btn"
                                                            onClick={() => handleDeleteQuiz(quiz.id)}
                                                        >
                                                            🗑️
                                                        </button>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            )}
                        </>
                    )}
                </div>
            </div>
        </>
    );
}

export default Sidebar;
