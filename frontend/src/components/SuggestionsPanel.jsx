import React from 'react'
import './SuggestionsPanel.css'

function SuggestionsPanel({
  suggestions,
  onGetSuggestions,
  onApply,
  loading,
  hasJobDescription
}) {
  return (
    <div className="suggestions-panel">
      <div className="suggestions-header">
        <h3>Suggestions</h3>
        <button
          className="btn-get-suggestions"
          onClick={onGetSuggestions}
          disabled={loading || !hasJobDescription}
          title={!hasJobDescription ? 'Enter a job description first' : ''}
        >
          {loading ? 'Loading…' : 'Get suggestions'}
        </button>
      </div>
      <div className="suggestions-list">
        {!suggestions.length && !loading && (
          <p className="suggestions-empty">Get suggestions to see small edits you can apply one by one.</p>
        )}
        {suggestions.map((s) => (
          <div key={s.id || s.old_fragment} className="suggestion-card">
            <p className="suggestion-desc">{s.description}</p>
            <button
              className="btn-apply"
              onClick={() => onApply(s)}
            >
              Apply
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

export default SuggestionsPanel
