const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'

function getToken() {
  if (typeof window === 'undefined') return ''
  return localStorage.getItem('token') || ''
}

async function apiFetch(path: string, options: RequestInit = {}) {
  const headers = new Headers(options.headers || {})
  headers.set('Content-Type', headers.get('Content-Type') || 'application/json')
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    throw new Error(data.detail || 'Request failed')
  }
  return response.json()
}

export async function register(email: string, password: string, fullName?: string) {
  return apiFetch('/auth/register', {
    method: 'POST',
    body: JSON.stringify({ email, password, full_name: fullName || null }),
  })
}

export async function login(email: string, password: string) {
  return apiFetch('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

export async function me() {
  return apiFetch('/auth/me')
}

export async function getDocuments() {
  return apiFetch('/documents')
}

export async function uploadDocument(file: File) {
  const form = new FormData()
  form.append('file', file)
  const token = getToken()
  const response = await fetch(`${API_BASE_URL}/documents/upload`, {
    method: 'POST',
    headers: token ? { Authorization: `Bearer ${token}` } : undefined,
    body: form,
  })
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    throw new Error(data.detail || 'Upload failed')
  }
  return response.json()
}

export async function importUrl(url: string, title?: string) {
  return apiFetch('/documents/from-url', {
    method: 'POST',
    body: JSON.stringify({ url, title }),
  })
}

export async function summarizeDocument(documentId: number, mode: string) {
  return apiFetch(`/documents/${documentId}/summarize`, {
    method: 'POST',
    body: JSON.stringify({ mode }),
  })
}

export async function chatWithDocument(documentId: number, question: string, conversationId?: number) {
  return apiFetch(`/documents/${documentId}/chat`, {
    method: 'POST',
    body: JSON.stringify({ question, conversation_id: conversationId || null }),
  })
}
