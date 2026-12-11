export function Sidebar({
  currentPreview,
  previousChatThreadId,
  isSending,
  onNewChat,
  onSelectThread,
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
        {previousChatThreadId.map((id) => (
          <button
            className="sidebar-thread"
            key={id}
            onClick={() => onSelectThread(id)}
            disabled={isSending}
          >
            <span className="conversation-dot" />
            <span>Conversation {String(id).slice(0, 8)}</span>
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
  )
}
