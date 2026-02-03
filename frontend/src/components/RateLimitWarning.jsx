/**
 * Rate Limit Warning Component
 */
import React from 'react';
import './ApiKeyModal.css';

export default function RateLimitWarning({ isOpen, onClose, onOpenApiKey }) {
    if (!isOpen) return null;

    return (
        <div className="rate-limit-overlay">
            <div className="rate-limit-warning">
                <div className="warning-icon">⚠️</div>
                <h2>API Rate Limit Reached!</h2>
                <p>Your Google Gemini API key has reached its usage limit.</p>
                <p>This usually resets after a few minutes, or you can add a new API key.</p>

                <div className="actions">
                    <button
                        className="btn-danger"
                        onClick={() => {
                            onClose();
                            onOpenApiKey();
                        }}
                    >
                        🔑 Add New API Key
                    </button>
                    <button
                        className="btn-secondary"
                        onClick={onClose}
                    >
                        Try Later
                    </button>
                </div>
            </div>
        </div>
    );
}
