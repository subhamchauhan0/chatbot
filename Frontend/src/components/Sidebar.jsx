export function Sidebar({
  currentPreview,
  threads,
  activeThreadId,
  isSending,
  onNewChat,
  onSelectThread,
  onDeleteThread,
}) {
  return (
    <aside className="sidebar">
      <a className="brand" href="#top" aria-label="Morrow home">
        <span className="brand-mark" aria-hidden="true">m</span>
        <span>morrow<span className="brand-period">.</span></span>
      </a>

      <button className="new-chat-button" onClick={onNewChat} disabled={isSending}>
        <span aria-hidden="true">+</span> New conversation
      </button>

      <div className="sidebar-label">YOUR SPACE</div>
      <div className="sidebar-current">
        <span className="conversation-dot" />
        <span>{currentPreview || 'A fresh start'}</span>
      </div>

      <div className="thread-list" aria-label="Previous conversations">
        {threads.map((thread) => {
          const isActive = thread.thread_id === activeThreadId
          return (
            <div className={`thread-item${isActive ? ' is-active' : ''}`} key={thread.thread_id}>
              <button
                type="button"
                className="sidebar-thread"
                onClick={() => onSelectThread(thread.thread_id)}
                disabled={isSending}
                title={thread.title}
              >
                <span className="conversation-dot" />
                <span className="sidebar-thread-title">{thread.title}</span>
              </button>
              <button
                type="button"
                className="delete-thread-button"
                onClick={() => onDeleteThread(thread.thread_id)}
                disabled={isSending}
                aria-label={`Delete ${thread.title}`}
                title="Delete conversation"
              >
                ×
              </button>
            </div>
          )
        })}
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
  )
}
