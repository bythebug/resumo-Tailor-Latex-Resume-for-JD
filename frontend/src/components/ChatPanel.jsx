import React, { useRef, useEffect } from 'react'
import './ChatPanel.css'

function ChatPanel({ messages, onSend, loading }) {
  const [input, setInput] = React.useState('')
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSubmit = (e) => {
    e.preventDefault()
    const msg = input.trim()
    if (!msg || loading) return
    onSend(msg)
    setInput('')
  }

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <h3>Chat</h3>
      </div>
      <div className="chat-messages">
        {messages.length === 0 && (
          <p className="chat-placeholder">Ask for wording changes, tips, or a specific edit. E.g. &quot;Emphasize Python more&quot; or &quot;Shorten the summary&quot;</p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-msg chat-msg-${m.role}`}>
            <span className="chat-role">{m.role === 'user' ? 'You' : 'Assistant'}</span>
            <div className="chat-content">{m.content}</div>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          type="text"
          className="chat-input"
          placeholder="Ask about your resume..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button type="submit" className="chat-send" disabled={loading || !input.trim()}>
          Send
        </button>
      </form>
    </div>
  )
}

export default ChatPanel
