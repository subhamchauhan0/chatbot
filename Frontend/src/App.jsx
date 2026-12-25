import './App.css'
import { ChatMessages } from './components/ChatMessages'
import { Composer } from './components/Composer'
import { Sidebar } from './components/Sidebar'
import { WelcomeScreen } from './components/WelcomeScreen'
import { useChat } from './hooks/useChat'

function App() {
  const {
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
    activeThreadId,
    messagesEndRef,
    fileInputRef,
    onFileChange,
    clearSelectedFile,
    sendMessage,
    startNewChat,
    showPreviousChat,
    deleteChatThread,
  } = useChat()

  return (
    <div className="chat-app">
      <Sidebar
        currentPreview={messages[0]?.content}
        threads={threads}
        activeThreadId={activeThreadId}
        isSending={isSending}
        onNewChat={startNewChat}
        onSelectThread={showPreviousChat}
        onDeleteThread={deleteChatThread}
      />

      <main className="chat-main" id="top">
        <header className="topbar">
          <div className="model-label">
            <span className="status-dot" /> Morrow <span className="model-version">ASSISTANT</span>
          </div>
          <button className="topbar-action" onClick={startNewChat} disabled={isSending}>
            New chat <span aria-hidden="true">↗</span>
          </button>
        </header>

        <section className={`conversation ${messages.length ? 'has-messages' : 'is-empty'}`} aria-live="polite">
          {messages.length === 0 ? (
            <WelcomeScreen onSelectPrompt={sendMessage} />
          ) : (
            <ChatMessages
              messages={messages}
              isSending={isSending}
              error={error}
              messagesEndRef={messagesEndRef}
            />
          )}
        </section>

        <Composer
          prompt={prompt}
          onPromptChange={setPrompt}
          onSubmit={sendMessage}
          selectedFile={selectedFile}
          isSending={isSending}
          isUploading={isUploading}
          fileInputRef={fileInputRef}
          onFileChange={onFileChange}
          onClearFile={clearSelectedFile}
          uploadMessage={uploadMessage}
          uploadFailed={uploadFailed}
          showStandaloneError={messages.length === 0}
          error={error}
        />
      </main>
    </div>
  )
}

export default App
