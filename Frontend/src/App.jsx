import { useEffect, useRef, useState } from 'react'
import './App.css'
import axios from './axios/axios'

function App() {
  const [prompt, setPrompt] = useState('')
  const [messages, setMessages] = useState([])
  const [threadId, setThreadId] = useState(() => crypto.randomUUID())
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState('')
  const messagesEndRef = useRef(null)
  const [previousChatThreadId, addThreadId] = useState([]); 
  const [selectedFile, setSelectedFile] = useState(null)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadMessage, setUploadMessage] = useState('')
  const [uploadFailed, setUploadFailed] = useState(false)
  const fileInputRef = useRef(null)

  const onFileChange = (event) => {
      setSelectedFile(event.target.files?.[0] ?? null)
      setUploadMessage('')
      setUploadFailed(false)
  };

  const uploadSelectedFile = async (file) => {
    const formData = new FormData()
    formData.append('thread_id', threadId)
    formData.append('file', file)

    setIsUploading(true)
    setUploadMessage('')
    setUploadFailed(false)

    try {
      const response = await axios.post('/document-upload', formData)
      const uploadedName = response.data?.thread_metadata?.filename || response.data?.filename || file.name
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

  const clearSelectedFile = () => {
    setSelectedFile(null)
    setUploadMessage('')
    setUploadFailed(false)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }
  

  const getThread = async () => {
    try {
      const response = await axios.get('/getThread')
      addThreadId(response.data)
    } catch (sendError) {
      setError(sendError.message || 'Unable to reach the assistant. Check that the backend is running.')
    }
  }

  useEffect(() => {
    getThread()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function sendMessage(messageText = prompt) {
    const question = messageText.trim()
    if (!question || isSending || isUploading) return

    const fileToUpload = selectedFile
    setError('')
    setIsSending(true)

    if (fileToUpload) {
      const uploadedName = await uploadSelectedFile(fileToUpload)
      if (!uploadedName) {
        setIsSending(false)
        return
      }
    }

    setPrompt('')
    setMessages((current) => [
      ...current,
      { role: 'user', content: question, ...(fileToUpload ? { attachment: fileToUpload.name } : {}) },
      { role: 'assistant', content: '' },
    ])

    try {
      const response = await fetch('http://localhost:8080/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: question, thread_id: threadId }),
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

      function addChunk(line) {
        if (!line.trim()) return
        const chunk = JSON.parse(line)
        if (chunk.error) {
          throw new Error(chunk.error)
        }
        if (typeof chunk.content !== 'string') return
        
        setMessages((current) => {
          const updated = [...current]
          const lastMessage = updated[updated.length - 1]
          updated[updated.length - 1] = { ...lastMessage, content: lastMessage.content + chunk.content }
          return updated
        })

      }

      while (true) {
        const { value, done } = await reader.read()
        pending += decoder.decode(value, { stream: !done })
        const lines = pending.split('\n')
        pending = lines.pop() ?? ''
        lines.forEach(addChunk)
        if (done) break
      }
      if (pending.trim()) addChunk(pending)
    } catch (sendError) {
      setError(sendError.message || 'Unable to reach the assistant. Check that the backend is running.')
      setMessages((current) => current.at(-1)?.content
        ? current
        : current.slice(0, -1))
    } finally {
      setIsSending(false)
    }
  }

  function startNewChat() {
    if (isSending || isUploading) return
    setMessages([])
    if (messages.length > 0) {
      addThreadId((current) => current.some((id) => String(id) === String(threadId))
        ? current
        : [...current, String(threadId)])
    }
    setThreadId(crypto.randomUUID())
    setError('')
    setPrompt('')
    clearSelectedFile()
  }

  function handleSubmit(event) {
    event.preventDefault()
    sendMessage()
  }

  function handleComposerKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      sendMessage()
    }
  }

  async function showPreviousChat(thread_id) {
    if (isSending || isUploading) return
    setIsSending(true)
    setError('')
    clearSelectedFile()

    try {
      const response = await axios.get('/getChat/', {
        params: {
          id: thread_id,
          page: 1,
        },
      })
      if (messages.length > 0 ) {
        addThreadId((current) => current.some((id) => String(id) === String(threadId))
          ? current
          : [...current, String(threadId)])
      }
      setMessages(response.data)
      setThreadId(String(thread_id))
    } catch (sendError) {
      setError(sendError.message || 'Unable to load this conversation.')
    } finally {
      setIsSending(false)
    }
  }


  return (
    <div className="chat-app">
      <aside className="sidebar">
        <a className="brand" href="#top" aria-label="Morrow home">
          <span className="brand-mark" aria-hidden="true">m</span>
          <span>morrow<span className="brand-period">.</span></span>
        </a>

        <button className="new-chat-button" onClick={startNewChat} disabled={isSending}>
          <span aria-hidden="true">+</span> New conversation
        </button>

        <div className="sidebar-label">YOUR SPACE</div>
        <div className="sidebar-current">
          <span className="conversation-dot" />
          <span>{messages[0]?.content || 'A fresh start'}</span>
        </div>
        <div className="thread-list" aria-label="Previous conversations">
          {previousChatThreadId.map((id) => (
            <button
              className="sidebar-thread"
              key={id}
              onClick={() => showPreviousChat(id)}
              disabled={isSending}
            >
              <span className="conversation-dot" />
              <span>Conversation {id}</span>
            </button>
          ))}
        </div>

        <div className="sidebar-bottom">
          <div className="profile-avatar">Y</div>
          <div className="profile-copy">
            <strong>Your workspace</strong>
            <span>Personal plan</span>
          </div>
          <span className="profile-menu" aria-hidden="true">···</span>
        </div>
      </aside>

      <main className="chat-main" id="top">
        <header className="topbar">
          <div className="model-label"><span className="status-dot" /> Morrow <span className="model-version">ASSISTANT</span></div>
          <button className="topbar-action" onClick={startNewChat} disabled={isSending}>New chat <span aria-hidden="true">↗</span></button>
        </header>

        <section className={`conversation ${messages.length ? 'has-messages' : 'is-empty'}`} aria-live="polite">
          {messages.length === 0 ? (
            <div className="welcome">
              <div className="welcome-kicker"><span className="sparkle" aria-hidden="true">✳</span> A little room to think</div>
              <h1>What’s on<br />your mind<span className="heading-period">?</span></h1>
              <p className="welcome-copy">A question, a half-formed idea, a knot you’d like to untangle.<br className="desktop-break" /> We can start anywhere.</p>
              <div className="suggestions" aria-label="Suggested prompts">
                <button onClick={() => sendMessage('Help me make a plan for this week')}>Help me plan my week <span aria-hidden="true">↗</span></button>
                <button onClick={() => sendMessage('Explain a tricky idea simply')}>Explain something tricky <span aria-hidden="true">↗</span></button>
                <button onClick={() => sendMessage('Help me brainstorm a new idea')}>Let’s brainstorm <span aria-hidden="true">↗</span></button>
              </div>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((message, index) => (
                <article className={`message message-${message.role}`} key={`${index}-${message.role}`}>
                  {message.role === 'assistant' && <div className="assistant-avatar" aria-hidden="true">m</div>}
                  <div className="message-body">
                    <div className="message-author">{message.role === 'user' ? 'You' : 'Morrow'}</div>
                    {message.attachment && <div className="message-attachment">{message.attachment}</div>}
                    <p>{message.content || (isSending ? <span className="typing-indicator"><i /><i /><i /></span> : '')}</p>
                  </div>
                </article>
              ))}
              {error && <div className="error-message" role="alert">{error}</div>}
              <div ref={messagesEndRef} />
            </div>
          )}
        </section>

        <div className="composer-area">
          {error && messages.length === 0 && <div className="error-message" role="alert">{error}</div>}
          <form className="composer" onSubmit={handleSubmit}>
            <textarea
              aria-label="Message the assistant"
              placeholder={selectedFile ? 'Ask a question about your file...' : 'Ask anything...'}
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              onKeyDown={handleComposerKeyDown}
              disabled={isSending || isUploading}
              rows={1}
            />
            <input
              ref={fileInputRef}
              className="file-input"
              id="document-file"
              type="file"
              aria-label="Choose a document to upload"
              accept=".pdf,.doc,.docx,.txt,.md"
              onChange={onFileChange}
              disabled={isUploading || isSending}
            />
            <label className="file-picker" htmlFor="document-file">
              <span aria-hidden="true">+</span>
              <span className="file-picker-label">Add file</span>
            </label>
            <button className="send-button" type="submit" aria-label="Send message" disabled={!prompt.trim() || isSending || isUploading}>
              <span aria-hidden="true">↑</span>
            </button>
          </form>
          {selectedFile && (
            <div className="selected-file">
              <span className="selected-file-name" title={selectedFile.name}>{selectedFile.name}</span>
              {isUploading && <span className="selected-file-status">Uploading…</span>}
              <button type="button" className="remove-file-button" onClick={clearSelectedFile} disabled={isUploading || isSending} aria-label="Remove selected file">
                ×
              </button>
            </div>
          )}
          {uploadMessage && <p className={`upload-message${uploadFailed ? ' is-error' : ''}`} role={uploadFailed ? 'alert' : 'status'}>{uploadMessage}</p>}
          <p className="composer-note">Morrow can make mistakes. Check important details.</p>
        </div>
      </main>
    </div>
  )
}

export default App


