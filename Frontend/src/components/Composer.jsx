export function Composer({
  prompt,
  onPromptChange,
  onSubmit,
  selectedFile,
  isSending,
  isUploading,
  fileInputRef,
  onFileChange,
  onClearFile,
  uploadMessage,
  uploadFailed,
  showStandaloneError,
  error,
}) {
  function handleSubmit(event) {
    event.preventDefault()
    onSubmit()
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      onSubmit()
    }
  }

  return (
    <div className="composer-area">
      {showStandaloneError && error && <div className="error-message" role="alert">{error}</div>}
      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          aria-label="Message the assistant"
          placeholder={selectedFile ? 'Ask a question about your file...' : 'Ask anything...'}
          value={prompt}
          onChange={(event) => onPromptChange(event.target.value)}
          onKeyDown={handleKeyDown}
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
        <button
          className="send-button"
          type="submit"
          aria-label="Send message"
          disabled={!prompt.trim() || isSending || isUploading}
        >
          <span aria-hidden="true">↑</span>
        </button>
      </form>
      {selectedFile && (
        <div className="selected-file">
          <span className="selected-file-name" title={selectedFile.name}>{selectedFile.name}</span>
          {isUploading && <span className="selected-file-status">Uploading…</span>}
          <button
            type="button"
            className="remove-file-button"
            onClick={onClearFile}
            disabled={isUploading || isSending}
            aria-label="Remove selected file"
          >
            ×
          </button>
        </div>
      )}
      {uploadMessage && (
        <p className={`upload-message${uploadFailed ? ' is-error' : ''}`} role={uploadFailed ? 'alert' : 'status'}>
          {uploadMessage}
        </p>
      )}
      <p className="composer-note">Morrow can make mistakes. Check important details.</p>
    </div>
  )
}
