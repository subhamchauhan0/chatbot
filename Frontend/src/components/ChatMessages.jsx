import Markdown from 'react-markdown'
import rehypeHighlight from 'rehype-highlight'
import 'highlight.js/styles/github.css'

export function ChatMessages({ messages, isSending, error, messagesEndRef }) {
  return (
    <div className="message-list">
      {messages.map((message, index) => (
        <article className={`message message-${message.role}`} key={`${index}-${message.role}`}>
          {message.role === 'assistant' && <div className="assistant-avatar" aria-hidden="true">m</div>}
          <div className="message-body">
            <div className="message-author">{message.role === 'user' ? 'You' : 'Morrow'}</div>
            {message.attachment && <div className="message-attachment">{message.attachment}</div>}
            {message.content ? (
              message.role === 'assistant' ? (
                <div className="markdown-body">
                  <Markdown rehypePlugins={[rehypeHighlight]}>{message.content}</Markdown>
                </div>
              ) : (
                <p>{message.content}</p>
              )
            ) : (
              isSending && <span className="typing-indicator"><i /><i /><i /></span>
            )}
          </div>
        </article>
      ))}
      {error && <div className="error-message" role="alert">{error}</div>}
      <div ref={messagesEndRef} />
    </div>
  )
}
