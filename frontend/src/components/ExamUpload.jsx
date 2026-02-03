/**
 * Exam upload component
 */
import React, { useState } from 'react';
import { uploadExam } from '../api/client';

export default function ExamUpload({ onUploadComplete }) {
    const [file, setFile] = useState(null);
    const [name, setName] = useState('');
    const [uploading, setUploading] = useState(false);
    const [styleProfile, setStyleProfile] = useState(null);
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
        setStyleProfile(null);

        try {
            const result = await uploadExam(file, name);
            setStyleProfile(result.style_profile);
            onUploadComplete && onUploadComplete(result);
        } catch (err) {
            setError(err.response?.data?.detail || 'Upload failed');
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="upload-card">
            <h2>📝 Upload Example Exam</h2>
            <p className="description">Upload an example exam to match its style (optional)</p>

            <div className="file-input-wrapper">
                <input
                    type="file"
                    id="exam-file"
                    accept=".pdf,.txt"
                    onChange={handleFileChange}
                    disabled={uploading}
                />
                <label htmlFor="exam-file" className="file-label">
                    {file ? file.name : 'Choose file...'}
                </label>
            </div>

            {file && (
                <div className="form-group">
                    <label htmlFor="exam-name">Display Name:</label>
                    <input
                        type="text"
                        id="exam-name"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="e.g. Exam 2024"
                        disabled={uploading}
                    />
                </div>
            )}

            <button
                onClick={handleUpload}
                disabled={!file || uploading}
                className="btn-primary"
            >
                {uploading ? '⏳ Analyzing...' : '📤 Upload & Analyze'}
            </button>

            {error && (
                <div className="error-message">
                    ❌ {error}
                </div>
            )}

            {styleProfile && (
                <div className="success-message">
                    <p>✅ Exam analyzed successfully!</p>
                    <details className="style-preview">
                        <summary>View Style Profile</summary>
                        <div className="style-details">
                            <h4>Question Types:</h4>
                            <ul>
                                {styleProfile.question_types.map((qt, idx) => (
                                    <li key={idx}>{qt.type}: {qt.percentage}%</li>
                                ))}
                            </ul>

                            <h4>Difficulty Distribution:</h4>
                            <ul>
                                <li>Easy: {styleProfile.difficulty_distribution.easy}%</li>
                                <li>Medium: {styleProfile.difficulty_distribution.medium}%</li>
                                <li>Hard: {styleProfile.difficulty_distribution.hard}%</li>
                            </ul>

                            <h4>Style Notes:</h4>
                            <p>{styleProfile.style_notes}</p>
                        </div>
                    </details>
                </div>
            )}
        </div>
    );
}
