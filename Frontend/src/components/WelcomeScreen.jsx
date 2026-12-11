export function WelcomeScreen({ onSelectPrompt }) {
  return (
    <div className="welcome">
      <div className="welcome-kicker"><span className="sparkle" aria-hidden="true">✳</span> A little room to think</div>
      <h1>What’s on<br />your mind<span className="heading-period">?</span></h1>
      <p className="welcome-copy">
        A question, a half-formed idea, a knot you’d like to untangle.<br className="desktop-break" /> We can start anywhere.
      </p>
      <div className="suggestions" aria-label="Suggested prompts">
        <button onClick={() => onSelectPrompt('Help me make a plan for this week')}>
          Help me plan my week <span aria-hidden="true">↗</span>
        </button>
        <button onClick={() => onSelectPrompt('Explain a tricky idea simply')}>
          Explain something tricky <span aria-hidden="true">↗</span>
        </button>
        <button onClick={() => onSelectPrompt('Help me brainstorm a new idea')}>
          Let’s brainstorm <span aria-hidden="true">↗</span>
        </button>
      </div>
    </div>
  )
}
