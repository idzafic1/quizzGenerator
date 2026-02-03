/**
 * Dashboard component showing system status and quiz history
 */
import React, { useState, useEffect } from 'react';
import './Dashboard.css';

const API_BASE = 'http://localhost:8000';

function Dashboard({ onLoadQuiz, onClose }) {
    const [status, setStatus] = useState(null);
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [activeTab, setActiveTab] = useState('status');

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        setLoading(true);
        try {
            // Load system status
            const statusRes = await fetch(`${API_BASE}/api/history/status`);
            const statusData = await statusRes.json();
            setStatus(statusData);

            // Load quiz history
            const historyRes = await fetch(`${API_BASE}/api/history/quizzes`);
            const historyData = await historyRes.json();
            setHistory(historyData.quizzes || []);
        } catch (err) {
            setError('Failed to load data');
        } finally {
            setLoading(false);
        }
    };

    const handleDeleteQuiz = async (quizId) => {
        if (!confirm('Delete this quiz?')) return;

        try {
            await fetch(`${API_BASE}/api/history/quizzes/${quizId}`, {
                method: 'DELETE'
            });
            setHistory(history.filter(q => q.id !== quizId));
        } catch (err) {
            alert('Failed to delete quiz');
        }
    };

    const handleClearHistory = async () => {
        if (!confirm('Clear all quiz history?')) return;

        try {
            await fetch(`${API_BASE}/api/history/quizzes`, {
                method: 'DELETE'
            });
            setHistory([]);
        } catch (err) {
            alert('Failed to clear history');
        }
    };

    const formatDate = (isoString) => {
        return new Date(isoString).toLocaleString();
    };

    if (loading) {
        return (
            <div className="dashboard-overlay">
                <div className="dashboard-modal">
                    <div className="loading">Loading...</div>
                </div>
            </div>
        );
    }

    return (
        <div className="dashboard-overlay" onClick={onClose}>
            <div className="dashboard-modal" onClick={e => e.stopPropagation()}>
                <div className="dashboard-header">
                    <h2>📊 Dashboard</h2>
                    <button className="close-btn" onClick={onClose}>×</button>
                </div>

                <div className="dashboard-tabs">
                    <button
                        className={`tab ${activeTab === 'status' ? 'active' : ''}`}
                        onClick={() => setActiveTab('status')}
                    >
                        System Status
                    </button>
                    <button
                        className={`tab ${activeTab === 'history' ? 'active' : ''}`}
                        onClick={() => setActiveTab('history')}
                    >
                        Quiz History ({history.length})
                    </button>
                </div>

                <div className="dashboard-content">
                    {activeTab === 'status' && status && (
                        <div className="status-panel">
                            <div className="status-card">
                                <h3>📚 Textbook</h3>
                                {status.textbook.loaded ? (
                                    <div className="status-ok">
                                        <span className="status-icon">✅</span>
                                        <div>
                                            <strong>Loaded</strong>
                                            <p>{status.textbook.chunks} chunks indexed</p>
                                        </div>
                                    </div>
                                ) : (
                                    <div className="status-empty">
                                        <span className="status-icon">📭</span>
                                        <p>No textbook uploaded</p>
                                    </div>
                                )}
                            </div>

                            <div className="status-card">
                                <h3>📝 Exam Style</h3>
                                {status.exam.loaded ? (
                                    <div className="status-ok">
                                        <span className="status-icon">✅</span>
                                        <div>
                                            <strong>Analyzed</strong>
                                            <p>{status.exam.style?.style_notes?.substring(0, 100)}...</p>
                                        </div>
                                    </div>
                                ) : (
                                    <div className="status-empty">
                                        <span className="status-icon">📭</span>
                                        <p>No exam uploaded</p>
                                    </div>
                                )}
                            </div>

                            <div className="status-card">
                                <h3>📜 Quiz History</h3>
                                <div className="status-info">
                                    <strong>{status.history.count} quizzes</strong>
                                    {status.history.last_quiz && (
                                        <p>Last: {formatDate(status.history.last_quiz)}</p>
                                    )}
                                </div>
                            </div>
                        </div>
                    )}

                    {activeTab === 'history' && (
                        <div className="history-panel">
                            {history.length === 0 ? (
                                <div className="empty-history">
                                    <p>No quizzes generated yet.</p>
                                    <p>Generate a quiz and it will appear here!</p>
                                </div>
                            ) : (
                                <>
                                    <div className="history-actions">
                                        <button className="clear-btn" onClick={handleClearHistory}>
                                            🗑️ Clear All
                                        </button>
                                    </div>
                                    <div className="history-list">
                                        {history.map(quiz => (
                                            <div key={quiz.id} className="history-item">
                                                <div className="history-info">
                                                    <strong>Quiz #{quiz.id}</strong>
                                                    <p>{quiz.num_questions} questions</p>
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
                                </>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default Dashboard;
