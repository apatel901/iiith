import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
});

export const fetchSampleData = () => api.get('/sample-data').then(r => r.data);
export const analyzeGST = () => api.post('/analyze-gst').then(r => r.data);
export const runResearch = (data) => api.post('/research', data).then(r => r.data);
export const runScoring = (data) => api.post('/score', data).then(r => r.data);
export const runSimulation = (data) => api.post('/simulate', data).then(r => r.data);
export const generateCAM = (data) => api.post('/cam/generate', data).then(r => r.data);
export const getRiskSignals = (data) => api.post('/risk-signals', data).then(r => r.data);
export const runFullPipeline = (data) => api.post('/run-pipeline', data).then(r => r.data);
export const uploadDocument = (file) => {
  const formData = new FormData();
  formData.append('file', file);
  return api.post('/upload-document', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }).then(r => r.data);
};

export const downloadCAM = (format) =>
  api.get(`/cam/download/${format}`, { responseType: 'blob' }).then(r => {
    const url = window.URL.createObjectURL(new Blob([r.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `IntelliCredit_CAM.${format}`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  });

export default api;
