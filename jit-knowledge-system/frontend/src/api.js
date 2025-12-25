import axios from 'axios';

// Create axios instance with base URL
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Retrieve relevant documents for a case context
 * @param {Object} caseContext - The case context object
 * @param {number} topK - Number of results to return
 * @returns {Promise<Object>} Retrieval response
 */
export async function retrieveDocuments(caseContext, topK = 5) {
  const response = await api.post('/retrieve', {
    case_context: caseContext,
    top_k: topK,
  });
  return response.data;
}

/**
 * Get list of all documents
 * @returns {Promise<Object>} Document list
 */
export async function getDocuments() {
  const response = await api.get('/documents');
  return response.data;
}

/**
 * Get document by ID
 * @param {string} docId - Document ID
 * @returns {Promise<Object>} Document details
 */
export async function getDocument(docId) {
  const response = await api.get(`/documents/${docId}`);
  return response.data;
}

/**
 * Upload a new document
 * @param {FormData} formData - Form data with file and metadata
 * @returns {Promise<Object>} Upload response
 */
export async function uploadDocument(formData) {
  const response = await api.post('/documents/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
}

/**
 * Delete a document
 * @param {string} docId - Document ID
 * @returns {Promise<Object>} Delete response
 */
export async function deleteDocument(docId) {
  const response = await api.delete(`/documents/${docId}`);
  return response.data;
}

/**
 * Get PDF URL for a document
 * @param {string} docId - Document ID
 * @returns {string} PDF URL
 */
export function getPdfUrl(docId) {
  return `/api/documents/${docId}/pdf`;
}

/**
 * Health check
 * @returns {Promise<Object>} Health status
 */
export async function healthCheck() {
  const response = await axios.get('/health');
  return response.data;
}

export default api;
