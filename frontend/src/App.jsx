/**
 * Main App component with API key management and auto-refresh sources
 */
import React, { useState, useEffect } from 'react';
import TextbookUpload from './components/TextbookUpload';
import ExamUpload from './components/ExamUpload';
import QuizConfig from './components/QuizConfig';
import QuizDisplay from './components/QuizDisplay';
import Sidebar from './components/Sidebar';
import ApiKeyModal from './components/ApiKeyModal';
import RateLimitWarning from './components/RateLimitWarning';
import './styles/App.css';

const API_BASE = 'http://localhost:8000';

function App() {
    const [textbookUploaded, setTextbookUploaded] = useState(false);
    const [examUploaded, setExamUploaded] = useState(false);
    const [quiz, setQuiz] = useState(null);
    const [sidebarOpen, setSidebarOpen] = useState(false);
    const [loadingStatus, setLoadingStatus] = useState(true);
    const [apiKeyModalOpen, setApiKeyModalOpen] = useState(false);
    const [rateLimitWarning, setRateLimitWarning] = useState(false);
    // Key to trigger QuizConfig to reload sources
    const [sourceRefreshKey, setSourceRefreshKey] = useState(0);

    // Check system status on mount
    useEffect(() => {
        checkSystemStatus();
    }, []);

    const checkSystemStatus = async () => {
        try {
            const res = await fetch(`${API_BASE}/api/history/status`);
            const data = await res.json();

            if (data.textbook?.loaded) {
                setTextbookUploaded(true);
            }
            if (data.exam?.loaded) {
                setExamUploaded(true);
            }
        } catch (err) {
            console.error('Failed to check status:', err);
        } finally {
            setLoadingStatus(false);
        }
    };

    const handleTextbookUpload = (result) => {
        setTextbookUploaded(true);
        // Trigger QuizConfig to reload sources
        setSourceRefreshKey(prev => prev + 1);
    };

    const handleExamUpload = (result) => {
        setExamUploaded(true);
        // Trigger QuizConfig to reload sources
        setSourceRefreshKey(prev => prev + 1);
    };

    const handleQuizGenerated = async (result) => {
        // Check for rate limit error
        if (result.error && (result.error.includes('rate') || result.error.includes('limit') || result.error.includes('429'))) {
            setRateLimitWarning(true);
            return;
        }

        setQuiz(result);

        // Save to history
        try {
            await fetch(`${API_BASE}/api/history/quizzes`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(result)
            });
        } catch (err) {
            console.error('Failed to save quiz to history:', err);
        }
    };

    const handleQuestionRegenerate = (index, newQuestion) => {
        setQuiz(prevQuiz => {
            const newQuestions = [...prevQuiz.questions];
            newQuestions[index] = newQuestion;
            return {
                ...prevQuiz,
                questions: newQuestions
            };
        });
    };

    const handleLoadQuiz = (quizData) => {
        setQuiz({
            questions: quizData.questions,
            config: quizData.config
        });
    };

    return (
        <div className="app">
            <header className="app-header">
                <h1>🎓 Quiz Generator</h1>
                <div className="header-actions">
                    <button
                        className="header-btn"
                        onClick={() => setApiKeyModalOpen(true)}
                        title="API Key Settings"
                    >
                        🔑 API Key
                    </button>
                    <button
                        className="header-btn sidebar-toggle"
                        onClick={() => setSidebarOpen(true)}
                    >
                        📊 Dashboard
                    </button>
                </div>
                <p className="tagline">AI-Powered Quiz Generation with RAG</p>
            </header>

            <main className="app-main">
                {loadingStatus ? (
                    <div className="loading-status">Checking system status...</div>
                ) : (
                    <>
                        <section className="upload-section">
                            <div className="upload-grid">
                                <TextbookUpload onUploadComplete={handleTextbookUpload} />
                                <ExamUpload onUploadComplete={handleExamUpload} />
                            </div>

                            {textbookUploaded && (
                                <div className="status-banner success">
                                    ✅ Textbook loaded! You can now generate quizzes.
                                </div>
                            )}
                        </section>

                        {textbookUploaded && (
                            <section className="generation-section">
                                <QuizConfig
                                    onQuizGenerated={handleQuizGenerated}
                                    onRateLimitError={() => setRateLimitWarning(true)}
                                    refreshKey={sourceRefreshKey}
                                />
                            </section>
                        )}

                        {quiz && (
                            <section className="results-section">
                                <QuizDisplay
                                    quiz={quiz}
                                    onQuestionRegenerate={handleQuestionRegenerate}
                                />
                            </section>
                        )}
                    </>
                )}
            </main>

            <footer className="app-footer">
                <p>Built with FastAPI, React, Gemini, and FAISS</p>
            </footer>

            <Sidebar
                isOpen={sidebarOpen}
                onClose={() => setSidebarOpen(false)}
                onLoadQuiz={handleLoadQuiz}
            />

            <ApiKeyModal
                isOpen={apiKeyModalOpen}
                onClose={() => setApiKeyModalOpen(false)}
            />

            <RateLimitWarning
                isOpen={rateLimitWarning}
                onClose={() => setRateLimitWarning(false)}
                onOpenApiKey={() => setApiKeyModalOpen(true)}
            />
        </div>
    );
}

export default App;
