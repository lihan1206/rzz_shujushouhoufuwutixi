import http from './http'

export const authApi = {
  login: (data) => http.post('/auth/login', data),
  logout: () => http.post('/auth/logout'),
  getInfo: () => http.get('/auth/info'),
  changePassword: (data) => http.put('/auth/password', data),
}

export const projectApi = {
  list: (params) => http.get('/projects', { params }),
  get: (id) => http.get(`/projects/${id}`),
  create: (data) => http.post('/projects', data),
  update: (id, data) => http.put(`/projects/${id}`, data),
  remove: (id) => http.delete(`/projects/${id}`),
}

export const materialApi = {
  list: (pid) => http.get(`/materials/project/${pid}`),
  upload: (pid, formData) => http.post(`/materials/upload/${pid}`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  download: (mid) => http.get(`/materials/download/${mid}`, { responseType: 'blob' }),
  remove: (mid) => http.delete(`/materials/${mid}`),
  check: (pid) => http.get(`/materials/check/${pid}`),
}

export const documentApi = {
  generate: (pid, data) => http.post(`/documents/generate/${pid}`, data),
  list: (pid) => http.get(`/documents/list/${pid}`),
  download: (pid, filename) => http.get(`/documents/download/${pid}/${filename}`, { responseType: 'blob' }),
  pack: (pid) => http.post(`/documents/pack/${pid}`, {}, { responseType: 'blob' }),
  exportReport: () => http.get('/documents/export_report', { responseType: 'blob' }),
}

export const auditApi = {
  list: (pid) => http.get(`/audit/project/${pid}`),
  create: (pid, data) => http.post(`/audit/project/${pid}`, data),
  pending: (params) => http.get('/audit/pending', { params }),
}

export const submissionApi = {
  list: (pid) => http.get(`/submissions/project/${pid}`),
  create: (pid, data) => http.post(`/submissions/project/${pid}`, data),
  update: (sid, data) => http.put(`/submissions/${sid}`, data),
}

export const statisticsApi = {
  overview: () => http.get('/statistics/overview'),
  statusDistribution: () => http.get('/statistics/status_distribution'),
  trend: () => http.get('/statistics/trend'),
  channelDistribution: () => http.get('/statistics/channel_distribution'),
  monthly: (params) => http.get('/statistics/monthly', { params }),
}

export const userApi = {
  list: (params) => http.get('/users', { params }),
  create: (data) => http.post('/users', data),
  update: (id, data) => http.put(`/users/${id}`, data),
  remove: (id) => http.delete(`/users/${id}`),
  logs: (params) => http.get('/users/logs', { params }),
}
