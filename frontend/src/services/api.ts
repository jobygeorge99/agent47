import axios from 'axios';

export const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await api.post('/api/v1/auth/refresh', {
            refresh_token: refreshToken,
          });

          const { access_token } = response.data;
          localStorage.setItem('access_token', access_token);
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

          return api(originalRequest);
        }
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

// Chat API
export const chatAPI = {
  sendMessage: async (data: { content: string; conversation_id?: string; platform?: string }) => {
    const response = await api.post('/api/v1/chat/send', data);
    return response.data;
  },

  getConversationHistory: async (conversationId: string) => {
    const response = await api.get(`/api/v1/chat/history/${conversationId}`);
    return response.data;
  },

  getConversations: async () => {
    const response = await api.get('/api/v1/chat/conversations');
    return response.data;
  },

  getSuggestions: async () => {
    const response = await api.get('/api/v1/chat/suggestions');
    return response.data;
  },

  createTicket: async (data: { title: string; priority: string; category: string; description: string; assignee?: string }, conversationId: string) => {
    const response = await api.post(`/api/v1/chat/create-ticket?conversation_id=${conversationId}`, data);
    return response.data;
  },
};

// Auth API
export const authAPI = {
  login: async (data: { email: string; password: string }) => {
    const response = await api.post('/api/v1/auth/login', data);
    return response.data;
  },

  register: async (data: any) => {
    const response = await api.post('/api/v1/auth/register', data);
    return response.data;
  },

  logout: async () => {
    const response = await api.post('/api/v1/auth/logout');
    return response.data;
  },

  getCurrentUser: async () => {
    const response = await api.get('/api/v1/auth/me');
    return response.data;
  },

  updateUser: async (data: any) => {
    const response = await api.put('/api/v1/auth/me', data);
    return response.data;
  },

  refreshToken: async (refreshToken: string) => {
    const response = await api.post('/api/v1/auth/refresh', { refresh_token: refreshToken });
    return response.data;
  },
};

// Admin API
export const adminAPI = {
  getUsers: async () => {
    const response = await api.get('/api/v1/admin/users');
    return response.data;
  },

  createUser: async (data: any) => {
    const response = await api.post('/api/v1/admin/users', data);
    return response.data;
  },

  updateUser: async (userId: string, data: any) => {
    const response = await api.put(`/api/v1/admin/users/${userId}`, data);
    return response.data;
  },

  deleteUser: async (userId: string) => {
    const response = await api.delete(`/api/v1/admin/users/${userId}`);
    return response.data;
  },

  getKnowledgeBase: async () => {
    const response = await api.get('/api/v1/admin/knowledge');
    return response.data;
  },

  uploadDocument: async (data: FormData) => {
    const response = await api.post('/api/v1/admin/knowledge/upload', data, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  deleteDocument: async (documentId: string) => {
    const response = await api.delete(`/api/v1/admin/knowledge/${documentId}`);
    return response.data;
  },

  getAnalytics: async () => {
    const response = await api.get('/api/v1/admin/analytics');
    return response.data;
  },
};

// Knowledge Base API
export const knowledgeAPI = {
  search: async (query: string) => {
    const response = await api.get(`/api/v1/knowledge/search?q=${encodeURIComponent(query)}`);
    return response.data;
  },

  getDocuments: async () => {
    const response = await api.get('/api/v1/knowledge/documents');
    return response.data;
  },

  getDocument: async (documentId: string) => {
    const response = await api.get(`/api/v1/knowledge/documents/${documentId}`);
    return response.data;
  },
};

// Teams API
export const teamsAPI = {
  sendMessage: async (data: any) => {
    const response = await api.post('/api/v1/teams/messages', data);
    return response.data;
  },

  getAuthUrl: async () => {
    const response = await api.get('/api/v1/teams/auth');
    return response.data;
  },
};

export default api; 