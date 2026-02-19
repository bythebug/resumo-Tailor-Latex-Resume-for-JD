import React from 'react'
import SuggestionsPanel from './SuggestionsPanel'
import ChatPanel from './ChatPanel'
import './EditorPane.css'

function EditorPane({
  latexCode,
  jobDescription,
  onLatexChange,
  onJobDescriptionChange,
  suggestions,
  onGetSuggestions,
  onApplySuggestion,
  loadingSuggestions,
  chatMessages,
  onChatSend,
  loadingChat
}) {
  return (
    <div className="editor-pane">
      <div className="editor-section">
        <div className="editor-header">
          <h2>LaTeX Resume Code</h2>
        </div>
        <textarea
          className="latex-editor"
          value={latexCode}
          onChange={(e) => onLatexChange(e.target.value)}
          placeholder="Paste your LaTeX resume code here..."
          spellCheck={false}
        />
      </div>

      <div className="editor-section">
        <div className="editor-header">
          <h2>Job Description</h2>
        </div>
        <textarea
          className="job-description-editor"
          value={jobDescription}
          onChange={(e) => onJobDescriptionChange(e.target.value)}
          placeholder="Paste the job description here..."
        />
      </div>

      <SuggestionsPanel
        suggestions={suggestions}
        onGetSuggestions={onGetSuggestions}
        onApply={onApplySuggestion}
        loading={loadingSuggestions}
        hasJobDescription={!!jobDescription.trim()}
      />

      <ChatPanel
        messages={chatMessages}
        onSend={onChatSend}
        loading={loadingChat}
      />
    </div>
  )
}

export default EditorPane
