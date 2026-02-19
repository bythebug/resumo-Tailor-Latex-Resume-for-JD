import React, { useState, useEffect } from 'react'
import './ProjectManager.css'

function ProjectManager({ onLoad, onClose }) {
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProjects()
  }, [])

  const loadProjects = async () => {
    try {
      const response = await fetch('/api/projects')
      if (response.ok) {
        const data = await response.json()
        setProjects(data.projects)
      }
    } catch (error) {
      console.error('Error loading projects:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (projectId, e) => {
    e.stopPropagation()
    if (!confirm('Are you sure you want to delete this project?')) {
      return
    }

    try {
      const response = await fetch(`/api/projects/${projectId}`, {
        method: 'DELETE'
      })

      if (response.ok) {
        loadProjects()
      }
    } catch (error) {
      console.error('Error deleting project:', error)
      alert('Error deleting project')
    }
  }

  return (
    <div className="project-manager-overlay" onClick={onClose}>
      <div className="project-manager" onClick={(e) => e.stopPropagation()}>
        <div className="project-manager-header">
          <h2>Saved Projects</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>
        
        <div className="project-list">
          {loading ? (
            <div className="loading">Loading projects...</div>
          ) : projects.length === 0 ? (
            <div className="empty-state">
              <p>No saved projects</p>
              <p className="hint">Save your first project to get started!</p>
            </div>
          ) : (
            projects.map((project) => (
              <div
                key={project.id}
                className="project-item"
                onClick={() => onLoad(project)}
              >
                <div className="project-info">
                  <h3>{project.name}</h3>
                  <p className="project-meta">
                    Updated: {new Date(project.updated_at).toLocaleDateString()}
                    {project.has_job_description && ' • Has JD'}
                  </p>
                </div>
                <button
                  className="delete-btn"
                  onClick={(e) => handleDelete(project.id, e)}
                >
                  🗑️
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}

export default ProjectManager
