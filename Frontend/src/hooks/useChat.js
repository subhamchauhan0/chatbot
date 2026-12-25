import { useEffect, useRef, useState } from 'react'
import {
  deleteThread,
  fetchChatHistory,
  fetchThreads,
  streamChat,
  uploadDocument,
} from '../services/api'

function formatThreadTitle(text) {
  const normalized = String(text || '').replace(/\s+/g, ' ').trim()
  if (!normalized) return 'New conversation'
  return normalized.length > 42 ? `${normalized.slice(0, 42)}...` : normalized
}

function normalizeThreadItem(item) {
  if (typeof item === 'string') {
    return { thread_id: item, title: `Conversation ${item.slice(0, 8)}` }
  }
  return {
    thread_id: String(item.thread_id),
    title: item.title || 'New conversation',
  }
}

export function useChat() {
  const [prompt, setPrompt] = useState('')
  const [messages, setMessages] = useState([])
  const [threadId, setThreadId] = useState(() => crypto.randomUUID())
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState('')
  const [threads, setThreads] = useState([])
  const [selectedFile, setSelectedFile] = useState(null)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadMessage, setUploadMessage] = useState('')
  const [uploadFailed, setUploadFailed] = useState(false)

  const messagesEndRef = useRef(null)
  const fileInputRef = useRef(null)

  useEffect(() => {
    async function loadThreads() {
      try {
        const data = await fetchThreads()
        const seen = new Set()
        const normalized = []
        for (const item of data) {
          const entry = normalizeThreadItem(item)
          if (!seen.has(entry.thread_id)) {
            seen.add(entry.thread_id)
            normalized.push(entry)
          }
        }
        setThreads(normalized)
      } catch (loadError) {
        setError(loadError.message || 'Unable to reach the assistant. Check that the backend is running.')
      }
    }
    loadThreads()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  function onFileChange(event) {
    setSelectedFile(event.target.files?.[0] ?? null)
    setUploadMessage('')
    setUploadFailed(false)
  }

  function clearSelectedFile() {
    setSelectedFile(null)
    setUploadMessage('')
    setUploadFailed(false)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  async function uploadSelectedFile(file) {
    setIsUploading(true)
    setUploadMessage('')
    setUploadFailed(false)

    try {
      const data = await uploadDocument(threadId, file)
      const uploadedName = data?.thread_metadata?.filename || data?.filename || file.name
      setUploadMessage(`${uploadedName} uploaded successfully.`)
      setSelectedFile(null)
      if (fileInputRef.current) fileInputRef.current.value = ''
      return uploadedName
    } catch (uploadError) {
      setUploadMessage(uploadError.response?.data?.detail || 'Unable to upload this file.')
      setUploadFailed(true)
      return null
    } finally {
      setIsUploading(false)
    }
  }

  async function sendMessage(messageText = prompt) {
    const question = messageText.trim()
    if (!question || isSending || isUploading) return

    let attachedName = null
    if (selectedFile) {
      attachedName = await uploadSelectedFile(selectedFile)
      if (!attachedName) return
    }

    setPrompt('')
    setError('')
    setIsSending(true)
    setMessages((current) => [
      ...current,
      { role: 'user', content: question, ...(attachedName ? { attachment: attachedName } : {}) },
      { role: 'assistant', content: '' },
    ])

    setThreads((current) => {
      if (current.some((t) => t.thread_id === String(threadId))) {
        return current
      }
      return [{ thread_id: String(threadId), title: formatThreadTitle(question) }, ...current]
    })

    try {
      await streamChat({
        prompt: question,
        threadId,
        onChunk: (contentChunk) => {
          setMessages((current) => {
            const updated = [...current]
            const lastMessage = updated[updated.length - 1]
            updated[updated.length - 1] = {
              ...lastMessage,
              content: lastMessage.content + contentChunk,
            }
            return updated
          })
        },
      })
    } catch (sendError) {
      setError(sendError.message || 'Unable to reach the assistant. Check that the backend is running.')
      setMessages((current) => (current.at(-1)?.content ? current : current.slice(0, -1)))
    } finally {
      setIsSending(false)
    }
  }

  function startNewChat() {
    if (isSending || isUploading) return
    setMessages([])
    setThreadId(crypto.randomUUID())
    setError('')
    setPrompt('')
    clearSelectedFile()
  }

  async function showPreviousChat(targetThreadId) {
    if (isSending || isUploading) return
    setIsSending(true)
    setError('')
    clearSelectedFile()

    try {
      const history = await fetchChatHistory(targetThreadId, 1)
      setMessages(history)
      setThreadId(String(targetThreadId))
    } catch (loadError) {
      setError(loadError.message || 'Unable to load this conversation.')
    } finally {
      setIsSending(false)
    }
  }

  async function deleteChatThread(targetThreadId) {
    if (isSending || isUploading) return
    const targetId = String(targetThreadId)
    setError('')

    try {
      await deleteThread(targetId)
      setThreads((current) => current.filter((item) => item.thread_id !== targetId))
      if (targetId === String(threadId)) {
        setMessages([])
        setThreadId(crypto.randomUUID())
        setPrompt('')
        clearSelectedFile()
      }
    } catch (deleteError) {
      setError(deleteError.message || 'Unable to delete this conversation.')
    }
  }

  return {
    prompt,
    setPrompt,
    messages,
    error,
    isSending,
    isUploading,
    selectedFile,
    uploadMessage,
    uploadFailed,
    threads,
    activeThreadId: String(threadId),
    messagesEndRef,
    fileInputRef,
    onFileChange,
    clearSelectedFile,
    sendMessage,
    startNewChat,
    showPreviousChat,
    deleteChatThread,
  }
}
