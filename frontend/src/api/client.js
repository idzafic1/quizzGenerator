/**
 * API client for backend communication
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Textbook API
export const uploadTextbook = async (file, name) => {
    const formData = new FormData();
    formData.append('file', file);
    if (name) formData.append('name', name);

    const response = await api.post('/api/textbook/upload', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });

    return response.data;
};

export const getTextbookStatus = async () => {
    const response = await api.get('/api/textbook/status');
    return response.data;
};

export const clearTextbook = async () => {
    const response = await api.delete('/api/textbook/clear');
    return response.data;
};

// Exam API
export const uploadExam = async (file, name) => {
    const formData = new FormData();
    formData.append('file', file);
    if (name) formData.append('name', name);

    const response = await api.post('/api/exam/upload', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });

    return response.data;
};

export const getExamStyle = async () => {
    const response = await api.get('/api/exam/style');
    return response.data;
};

// Quiz API
export const generateQuiz = async (config) => {
    const response = await api.post('/api/quiz/generate', config);
    return response.data;
};

export const regenerateQuestion = async (config) => {
    const response = await api.post('/api/quiz/regenerate-question', config);
    return response.data;
};
