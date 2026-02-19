import React, { useState, useEffect } from 'react'
import EditorPane from './components/EditorPane'
import PreviewPane from './components/PreviewPane'
import ProjectManager from './components/ProjectManager'
import Toolbar from './components/Toolbar'
import './App.css'

function App() {
  const [latexCode, setLatexCode] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [pdfUrl, setPdfUrl] = useState(null)
  const [isCompiling, setIsCompiling] = useState(false)
  const [showProjects, setShowProjects] = useState(false)
  const [currentProjectId, setCurrentProjectId] = useState(null)
  const [suggestions, setSuggestions] = useState([])
  const [loadingSuggestions, setLoadingSuggestions] = useState(false)
  const [chatMessages, setChatMessages] = useState([])
  const [loadingChat, setLoadingChat] = useState(false)

  // Load sample LaTeX template on mount
  useEffect(() => {
    const sampleLatex = `\\documentclass[11pt,a4paper]{article}
\\usepackage[utf8]{inputenc}
\\usepackage[T1]{fontenc}
\\usepackage{geometry}
\\geometry{margin=0.75in}
\\usepackage{enumitem}
\\usepackage{titlesec}

\\titleformat{\\section}
  {\\large\\bfseries}
  {}
  {0em}
  {}[\\titlerule]

\\titleformat{\\subsection}
  {\\normalsize\\bfseries}
  {}
  {0em}
  {}

\\pagestyle{empty}

\\begin{document}

\\begin{center}
{\\huge\\bfseries Your Name}\\\\
Email: your.email@example.com | Phone: (123) 456-7890 | LinkedIn: linkedin.com/in/yourprofile
\\end{center}

\\section*{Professional Summary}
Experienced software engineer with expertise in full-stack development...

\\section*{Experience}

\\subsection*{Software Engineer | Company Name | 2020 - Present}
\\begin{itemize}[leftmargin=*]
  \\item Developed and maintained web applications using React and Node.js
  \\item Collaborated with cross-functional teams to deliver high-quality software
  \\item Implemented CI/CD pipelines reducing deployment time by 40\\%
\\end{itemize}

\\section*{Skills}
\\textbf{Programming Languages:} Python, JavaScript, Java\\\\
\\textbf{Frameworks:} React, Node.js, Django\\\\
\\textbf{Tools:} Git, Docker, AWS

\\section*{Education}
\\textbf{Bachelor of Science in Computer Science}\\\\
University Name | 2016 - 2020

\\end{document}`
    setLatexCode(sampleLatex)
  }, [])

  const handleGetSuggestions = async () => {
    if (!jobDescription.trim()) {
      alert('Please enter a job description first')
      return
    }
    setLoadingSuggestions(true)
    try {
      const response = await fetch('/api/resume/suggestions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ latex_code: latexCode, job_description: jobDescription })
      })
      if (!response.ok) {
        const err = await response.json().catch(() => ({}))
        throw new Error(err.detail || 'Failed to get suggestions')
      }
      const data = await response.json()
      setSuggestions(data.suggestions || [])
    } catch (error) {
      console.error(error)
      alert(error.message)
    } finally {
      setLoadingSuggestions(false)
    }
  }

  const handleApplySuggestion = async (suggestion) => {
    try {
      const response = await fetch('/api/resume/apply-suggestion', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          latex_code: latexCode,
          old_fragment: suggestion.old_fragment,
          new_fragment: suggestion.new_fragment
        })
      })
      if (!response.ok) {
        const err = await response.json().catch(() => ({}))
        throw new Error(err.detail || 'Failed to apply')
      }
      const data = await response.json()
      setLatexCode(data.latex_code)
      setSuggestions((prev) => prev.filter((s) => s.old_fragment !== suggestion.old_fragment))
      await compileLatex(data.latex_code)
    } catch (error) {
      console.error(error)
      alert(error.message)
    }
  }

  const handleChatSend = async (message) => {
    setChatMessages((prev) => [...prev, { role: 'user', content: message }])
    setLoadingChat(true)
    try {
      const response = await fetch('/api/resume/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          latex_code: latexCode,
          message,
          history: chatMessages
        })
      })
      if (!response.ok) {
        const err = await response.json().catch(() => ({}))
        throw new Error(err.detail || 'Chat failed')
      }
      const data = await response.json()
      setChatMessages((prev) => [...prev, { role: 'assistant', content: data.reply }])
    } catch (error) {
      console.error(error)
      setChatMessages((prev) => [...prev, { role: 'assistant', content: `Error: ${error.message}` }])
    } finally {
      setLoadingChat(false)
    }
  }

  const compileLatex = async (code = null) => {
    const codeToCompile = code || latexCode
    if (!codeToCompile.trim()) {
      alert('Please enter LaTeX code')
      return
    }

    setIsCompiling(true)
    try {
      const response = await fetch('/api/resume/compile', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ latex_code: codeToCompile })
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || 'Compilation failed')
      }

      const data = await response.json()
      // Generate preview URL
      const filename = data.pdf_path.split('/').pop()
      setPdfUrl(`/api/resume/preview/${filename}`)
    } catch (error) {
      console.error('Error compiling LaTeX:', error)
      alert('Error compiling LaTeX: ' + error.message)
    } finally {
      setIsCompiling(false)
    }
  }

  const handleSaveProject = async (projectName) => {
    try {
      const response = await fetch('/api/projects/save', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          project_name: projectName,
          latex_code: latexCode,
          job_description: jobDescription
        })
      })

      if (!response.ok) {
        throw new Error('Failed to save project')
      }

      const data = await response.json()
      setCurrentProjectId(data.project_id)
      alert('Project saved successfully!')
      setShowProjects(false)
    } catch (error) {
      console.error('Error saving project:', error)
      alert('Error saving project: ' + error.message)
    }
  }

  const handleLoadProject = async (project) => {
    try {
      const response = await fetch(`/api/projects/${project.id}`)
      if (!response.ok) {
        throw new Error('Failed to load project')
      }

      const data = await response.json()
      setLatexCode(data.latex_code)
      setJobDescription(data.job_description || '')
      setCurrentProjectId(project.id)
      setShowProjects(false)
      // Compile the loaded resume
      setTimeout(() => compileLatex(data.latex_code), 500)
    } catch (error) {
      console.error('Error loading project:', error)
      alert('Error loading project: ' + error.message)
    }
  }

  const handleExportPDF = async () => {
    if (!currentProjectId) {
      // Compile current code and download
      await compileLatex()
      if (pdfUrl) {
        const link = document.createElement('a')
        link.href = pdfUrl
        link.download = 'resume.pdf'
        link.click()
      }
      return
    }

    try {
      const response = await fetch(`/api/projects/${currentProjectId}/export/pdf`, {
        method: 'POST'
      })

      if (!response.ok) {
        throw new Error('Failed to export PDF')
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'resume.pdf'
      link.click()
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Error exporting PDF:', error)
      alert('Error exporting PDF: ' + error.message)
    }
  }

  const handleExportZip = async () => {
    if (!currentProjectId) {
      alert('Please save the project first')
      return
    }

    try {
      const response = await fetch(`/api/projects/${currentProjectId}/export/zip`, {
        method: 'POST'
      })

      if (!response.ok) {
        throw new Error('Failed to export ZIP')
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `resume_project_${currentProjectId}.zip`
      link.click()
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Error exporting ZIP:', error)
      alert('Error exporting ZIP: ' + error.message)
    }
  }

  return (
    <div className="app">
      <Toolbar
        onCompile={() => compileLatex()}
        onSave={handleSaveProject}
        onShowProjects={() => setShowProjects(!showProjects)}
        onExportPDF={handleExportPDF}
        onExportZip={handleExportZip}
        isCompiling={isCompiling}
      />
      
      {showProjects && (
        <ProjectManager
          onLoad={handleLoadProject}
          onClose={() => setShowProjects(false)}
        />
      )}

      <div className="main-content">
        <EditorPane
          latexCode={latexCode}
          jobDescription={jobDescription}
          onLatexChange={setLatexCode}
          onJobDescriptionChange={setJobDescription}
          suggestions={suggestions}
          onGetSuggestions={handleGetSuggestions}
          onApplySuggestion={handleApplySuggestion}
          loadingSuggestions={loadingSuggestions}
          chatMessages={chatMessages}
          onChatSend={handleChatSend}
          loadingChat={loadingChat}
        />
        <PreviewPane
          pdfUrl={pdfUrl}
          onCompile={() => compileLatex()}
        />
      </div>
    </div>
  )
}

export default App
