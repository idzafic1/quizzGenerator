/**
 * API Key Settings Modal
 */
import React, { useState } from 'react';
import './ApiKeyModal.css';

const API_BASE = 'http://localhost:8000';

export default function ApiKeyModal({ isOpen, onClose }) {
    const [apiKey, setApiKey] = useState('');
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState(null);

    const handleSave = async () => {
        if (!apiKey.trim()) {
            setMessage({ type: 'error', text: 'Please enter an API key' });
            return;
        }

        if (!apiKey.startsWith('AIza')) {
            setMessage({ type: 'error', text: 'Invalid key format. Gemini API keys start with "AIza..."' });
            return;
        }

        setSaving(true);
        setMessage(null);

        try {
            const response = await fetch(`${API_BASE}/api/settings/api-key`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ api_key: apiKey })
            });

            if (response.ok) {
                setMessage({ type: 'success', text: '✅ API key saved successfully!' });
                setApiKey('');
                setTimeout(() => onClose(), 1500);
            } else {
                const data = await response.json();
                setMessage({ type: 'error', text: data.detail || 'Failed to save API key' });
            }
        } catch (err) {
            setMessage({ type: 'error', text: 'Connection error. Is the backend running?' });
        } finally {
            setSaving(false);
        }
    };

    if (!isOpen) return null;

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>🔑 API Key Settings</h2>
                    <button className="modal-close" onClick={onClose}>×</button>
                </div>

                <div className="modal-body">
                    <div className="api-key-info">
                        <div className="info-box">
                            <h3>⚠️ Google Gemini API Key Required</h3>
                            <p>This app uses <strong>Google Gemini AI</strong> for quiz generation.</p>
                            <p>You need a <strong>free</strong> Google Gemini API key.</p>
                        </div>

                        <div className="steps">
                            <h4>How to get your API key:</h4>
                            <ol>
                                <li>Go to <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener noreferrer">Google AI Studio</a></li>
                                <li>Sign in with your Google account</li>
                                <li>Click "Create API Key"</li>
                                <li>Copy the key and paste it below</li>
                            </ol>
                        </div>
                    </div>

                    <div className="form-group">
                        <label htmlFor="api-key">Gemini API Key:</label>
                        <input
                            type="password"
                            id="api-key"
                            value={apiKey}
                            onChange={(e) => setApiKey(e.target.value)}
                            placeholder="AIza..."
                            disabled={saving}
                        />
                        <small>Your key is stored locally and never shared.</small>
                    </div>

                    {message && (
                        <div className={`message ${message.type}`}>
                            {message.text}
                        </div>
                    )}

                    <button
                        className="btn-primary btn-large"
                        onClick={handleSave}
                        disabled={saving}
                    >
                        {saving ? '⏳ Saving...' : '💾 Save API Key'}
                    </button>
                </div>
            </div>
        </div>
    );
}
