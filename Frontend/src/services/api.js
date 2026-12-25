import axios from 'axios'

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
})

export async function fetchThreads() {
  const response = await apiClient.get('/getThread')
  return response.data
}

export async function deleteThread(threadId) {
  const response = await apiClient.delete(`/thread/${encodeURIComponent(threadId)}`)
  return response.data
}

export async function fetchChatHistory(threadId, page = 1) {
  const response = await apiClient.get('/getChat/', {
    params: { id: threadId, page },
  })
  return response.data
}

export async function uploadDocument(threadId, file) {
  const formData = new FormData()
  formData.append('thread_id', threadId)
  formData.append('file', file)

  const response = await apiClient.post('/document-upload', formData)
  return response.data
}

export async function streamChat({ prompt, threadId, onChunk }) {
  const response = await fetch(`${API_BASE_URL}/chat/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, thread_id: threadId }),
  })

  if (!response.ok) {
    throw new Error(`The server returned ${response.status}.`)
  }
  if (!response.body) {
    throw new Error('This browser cannot read the response stream.')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let pending = ''

  function processLine(line) {
    if (!line.trim()) return
    const chunk = JSON.parse(line)
    if (chunk.error) {
      throw new Error(chunk.error)
    }
    if (typeof chunk.content === 'string') {
      onChunk(chunk.content)
    }
  }

  while (true) {
    const { value, done } = await reader.read()
    pending += decoder.decode(value, { stream: !done })
    const lines = pending.split('\n')
    pending = lines.pop() ?? ''
    lines.forEach(processLine)
    if (done) break
  }

  if (pending.trim()) {
    processLine(pending)
  }
}
