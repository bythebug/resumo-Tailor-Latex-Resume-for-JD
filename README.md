# Resumo - Tailor LaTeX resumes for JD.

**Open source** · [bythebug](https://github.com/bythebug)

Resumo helps you tailor your LaTeX resume to job descriptions: paste your resume and a JD, get suggestions, apply edits, and chat with the assistant—all without regenerating the whole document. Simply paste your LaTeX resume code and a job description, and Resumo will intelligently update your resume to include relevant keywords and highlight matching experiences.

## Features

- **Dual-Pane Editor**: Edit LaTeX code and job description side-by-side
- **AI-Powered Updates**: Automatically update your resume based on job description using Ollama (local) or Anthropic Claude
- **Real-Time PDF Preview**: See your resume as you edit with live PDF compilation
- **Project Management**: Save and load multiple resume projects
- **Export Options**: Download PDF or export project as ZIP file
- **Modern UI**: Clean, responsive interface built with React

## Prerequisites

- Python 3.8+
- Node.js 16+ and npm
- LaTeX distribution (TeX Live, MacTeX, or MiKTeX)
  - Make sure `pdflatex` is available in your PATH
- **For local AI (default)**: [Ollama](https://ollama.com) installed and a model pulled (e.g. `ollama pull llama3.2`)

## Installation

### 1. Clone and Setup Backend

```bash
# Install Python dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Optional: Use local Ollama (default) or Anthropic
# LLM_PROVIDER=ollama   # default; requires Ollama running and e.g. ollama pull llama3.2
# LLM_PROVIDER=anthropic
# ANTHROPIC_API_KEY=your_key_here   # only if LLM_PROVIDER=anthropic
```

### 2. Setup Frontend

```bash
cd frontend
npm install
```

## Running the Application

### Start Backend Server

```bash
# From project root
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Or:

```bash
python -m backend.main
```

### Start Frontend Development Server

```bash
# From frontend directory
cd frontend
npm run dev
```

The application will be available at `http://localhost:3000`

## Usage

1. **Paste Your LaTeX Resume**: Copy your LaTeX resume code from Overleaf and paste it in the left pane
2. **Enter Job Description**: Paste the job description in the right pane
3. **Update Resume**: Click "✨ Update Resume" to let AI customize your resume
4. **Preview**: Click "📄 Compile PDF" to see the generated PDF
5. **Save Project**: Click "💾 Save Project" to save your work
6. **Export**: Use "⬇️ Export PDF" or "📦 Export ZIP" to download your resume

## Project Structure

```
resumo/
├── backend/
│   ├── main.py                 # FastAPI application
│   └── services/
│       ├── llm_service.py      # LLM integration for resume updates
│       ├── latex_service.py    # LaTeX compilation service
│       └── project_service.py  # Project management service
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Main application component
│   │   └── components/        # React components
│   └── package.json
├── storage/                    # Generated files (auto-created)
│   ├── projects/              # Saved projects
│   └── temp/                  # Temporary PDF files
├── requirements.txt
└── README.md
```

## API Endpoints

- `POST /api/resume/update` - Update resume based on job description
- `POST /api/resume/compile` - Compile LaTeX to PDF
- `GET /api/resume/preview/{filename}` - Get PDF preview
- `POST /api/projects/save` - Save a project
- `GET /api/projects` - List all projects
- `GET /api/projects/{id}` - Get project details
- `DELETE /api/projects/{id}` - Delete a project
- `POST /api/projects/{id}/export/pdf` - Export PDF
- `POST /api/projects/{id}/export/zip` - Export ZIP

## Configuration

Edit `.env` file to configure:

- **LLM (default: local Ollama)**  
  - `LLM_PROVIDER=ollama` – use local Ollama (no API key).  
  - `OLLAMA_BASE_URL` – Ollama API base (default: `http://localhost:11434/v1`).  
  - `OLLAMA_MODEL` – model name (default: `llama3.2`). Pull with `ollama pull llama3.2`.  
  - `LLM_PROVIDER=anthropic` – use Anthropic Claude; then set `ANTHROPIC_API_KEY`.
- `ANTHROPIC_API_KEY`: Required only when `LLM_PROVIDER=anthropic`.
- `HOST`, `PORT`, `STORAGE_DIR`: Server and storage (defaults: 0.0.0.0, 8000, ./storage).

## Troubleshooting

### LaTeX Compilation Errors

- Ensure `pdflatex` is installed and in your PATH
- Check that your LaTeX code is valid
- Some LaTeX packages may need to be installed separately

### PDF Preview Not Showing

- Check browser console for errors
- Ensure backend is running and accessible
- Verify CORS settings if accessing from different domain

### LLM Errors

- **Ollama**: Ensure Ollama is running (`ollama serve`) and the model is pulled (`ollama pull llama3.2`). If you see "connection refused", start Ollama first.
- **Anthropic**: Verify `ANTHROPIC_API_KEY` in `.env`, check quota at https://console.anthropic.com/, and ensure you have internet.

## Author

**Suraj Van Verma** · [@bythebug](https://github.com/bythebug) · [LinkedIn](https://linkedin.com/in/bythebug)

## License

MIT License — see [LICENSE](LICENSE).

## Contributing

Contributions are welcome! Open an issue or submit a Pull Request.
