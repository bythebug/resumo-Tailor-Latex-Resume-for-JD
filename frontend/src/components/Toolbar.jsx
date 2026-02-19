import React, { useState } from 'react'
import './Toolbar.css'

function Toolbar({
  onCompile,
  onSave,
  onShowProjects,
  onExportPDF,
  onExportZip,
  isCompiling
}) {
  const [showSaveDialog, setShowSaveDialog] = useState(false)
  const [projectName, setProjectName] = useState('')

  const handleSaveClick = () => {
    setShowSaveDialog(true)
  }

  const handleSaveConfirm = () => {
    if (projectName.trim()) {
      onSave(projectName)
      setProjectName('')
      setShowSaveDialog(false)
    }
  }

  return (
    <div className="toolbar">
      <div className="toolbar-left">
        <h1 className="toolbar-title">Resumo</h1>
      </div>
      
      <div className="toolbar-center">
        <button
          className="toolbar-btn"
          onClick={onCompile}
          disabled={isCompiling}
        >
          {isCompiling ? 'Compiling...' : '📄 Compile PDF'}
        </button>
      </div>

      <div className="toolbar-right">
        <button className="toolbar-btn" onClick={handleSaveClick}>
          💾 Save Project
        </button>
        
        <button className="toolbar-btn" onClick={onShowProjects}>
          📁 Projects
        </button>
        
        <button className="toolbar-btn" onClick={onExportPDF}>
          ⬇️ Export PDF
        </button>
        
        <button className="toolbar-btn" onClick={onExportZip}>
          📦 Export ZIP
        </button>
      </div>

      {showSaveDialog && (
        <div className="save-dialog-overlay" onClick={() => setShowSaveDialog(false)}>
          <div className="save-dialog" onClick={(e) => e.stopPropagation()}>
            <h3>Save Project</h3>
            <input
              type="text"
              placeholder="Project name"
              value={projectName}
              onChange={(e) => setProjectName(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSaveConfirm()}
              autoFocus
            />
            <div className="save-dialog-actions">
              <button onClick={handleSaveConfirm}>Save</button>
              <button onClick={() => setShowSaveDialog(false)}>Cancel</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Toolbar
