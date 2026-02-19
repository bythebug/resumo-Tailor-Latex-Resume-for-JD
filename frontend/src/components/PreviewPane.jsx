import React, { useEffect, useRef } from 'react'
import './PreviewPane.css'

function PreviewPane({ pdfUrl, onCompile }) {
  const iframeRef = useRef(null)

  useEffect(() => {
    if (pdfUrl && iframeRef.current) {
      iframeRef.current.src = pdfUrl
    }
  }, [pdfUrl])

  return (
    <div className="preview-pane">
      <div className="preview-header">
        <h2>PDF Preview</h2>
        {!pdfUrl && (
          <button className="compile-btn" onClick={onCompile}>
            Compile to Preview
          </button>
        )}
      </div>
      
      <div className="preview-content">
        {pdfUrl ? (
          <iframe
            ref={iframeRef}
            src={pdfUrl}
            className="pdf-iframe"
            title="PDF Preview"
          />
        ) : (
          <div className="preview-placeholder">
            <div className="placeholder-content">
              <p>📄</p>
              <p>No preview available</p>
              <p className="placeholder-hint">Click "Compile PDF" to generate preview</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default PreviewPane
