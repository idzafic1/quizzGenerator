/**
 * Textbook upload component
 */
import React, { useState } from 'react';
import { uploadTextbook, getTextbookStatus } from '../api/client';

export default function TextbookUpload({ onUploadComplete }) {
    const [file, setFile] = useState(null);
    const [name, setName] = useState('');
    const [uploading, setUploading] = useState(false);
    const [status, setStatus] = useState(null);
    const [error, setError] = useState(null);

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            setFile(selectedFile);
            // Default name to filename without extension
            const fileName = selectedFile.name.replace(/\.[^/.]+$/, "");
            setName(fileName);
            setError(null);
        }
    };

    const handleUpload = async () => {
        if (!file) {
            setError('Please select a file first');
            return;
        }

        setUploading(true);
        setError(null);
        setStatus(null);

        try {
            const result = await uploadTextbook(file, name);
            setStatus(result);
            onUploadComplete && onUploadComplete(result);
        } catch (err) {
            setError(err.response?.data?.detail || 'Upload failed');
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="upload-card">
            <h2>📚 Upload Textbook</h2>
            <p className="description">Upload your textbook material (PDF or TXT)</p>

            <div className="file-input-wrapper">
                <input
                    type="file"
                    id="textbook-file"
                    accept=".pdf,.txt"
                    onChange={handleFileChange}
                    disabled={uploading}
                />
                <label htmlFor="textbook-file" className="file-label">
                    {file ? file.name : 'Choose file...'}
                </label>
            </div>

            {file && (
                <div className="form-group">
                    <label htmlFor="textbook-name">Display Name:</label>
                    <input
                        type="text"
                        id="textbook-name"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="e.g. Computer Graphics 2024"
                        disabled={uploading}
                    />
                </div>
            )}

            <button
                onClick={handleUpload}
                disabled={!file || uploading}
                className="btn-primary"
            >
                {uploading ? '⏳ Processing...' : '📤 Upload & Process'}
            </button>

            {error && (
                <div className="error-message">
                    ❌ {error}
                </div>
            )}

            {status && (
                <div className="success-message">
                    <p>✅ {status.message}</p>
                    <div className="stats">
                        <div className="stat-item">
                            <span className="stat-label">Chunks:</span>
                            <span className="stat-value">{status.stats.total_chunks}</span>
                        </div>
                        <div className="stat-item">
                            <span className="stat-label">Tokens:</span>
                            <span className="stat-value">{status.stats.total_tokens}</span>
                        </div>
                        <div className="stat-item">
                            <span className="stat-label">Avg Size:</span>
                            <span className="stat-value">{Math.round(status.stats.avg_chunk_size)}</span>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
