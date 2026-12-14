import axios from 'axios';
import { AssessmentRequestPayload, AssessmentResponse, LabExtractionResponse, ModelCardInfo } from '../types';

// Use environment variable with local development fallback
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

export const apiService = {
  checkHealth: async () => {
    const res = await apiClient.get('/health');
    return res.data;
  },

  getModelInfo: async (): Promise<ModelCardInfo> => {
    const res = await apiClient.get('/model-info');
    return res.data;
  },

  submitAssessment: async (payload: AssessmentRequestPayload): Promise<AssessmentResponse> => {
    const res = await apiClient.post('/assessments', payload);
    return res.data;
  },

  uploadLabReport: async (file: File): Promise<LabExtractionResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await apiClient.post('/reports/extract', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return res.data;
  },

  getEducationContent: async () => {
    const res = await apiClient.get('/education');
    return res.data;
  },

  deleteUserData: async () => {
    const res = await apiClient.delete('/user-data');
    return res.data;
  },

  sendChatMessage: async (
    message: string,
    language: string = 'en',
    reportContext?: any,
    conversationHistory?: Array<{ sender: string; text: string }>,
    apiKey?: string,
    llmProvider?: string
  ): Promise<{ reply: string; suggested_topics: string[] }> => {
    const res = await apiClient.post('/chat', {
      message,
      language,
      report_context: reportContext,
      conversation_history: conversationHistory,
      api_key: apiKey,
      llm_provider: llmProvider
    });
    return res.data;
  }
};
