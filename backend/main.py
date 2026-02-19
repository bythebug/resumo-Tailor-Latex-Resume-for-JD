"""
Resumo - Tailor LaTeX resumes for JD.
Backend API using FastAPI
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv

from .services.latex_service import LatexService
from .services.llm_service import LLMService
from .services.project_service import ProjectService

load_dotenv()

app = FastAPI(title="Resumo - Tailor LaTeX resumes for JD.", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
latex_service = LatexService()
llm_service = LLMService()
project_service = ProjectService()


class ResumeUpdateRequest(BaseModel):
    latex_code: str
    job_description: str
    update_type: Optional[str] = "full"


class SuggestionsRequest(BaseModel):
    latex_code: str
    job_description: str


class ApplySuggestionRequest(BaseModel):
    latex_code: str
    old_fragment: str
    new_fragment: str


class ChatRequest(BaseModel):
    latex_code: str
    message: str
    history: Optional[list] = None  # list of {"role": "user"|"assistant", "content": "..."}


class ProjectSaveRequest(BaseModel):
    project_name: str
    latex_code: str
    job_description: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "Resumo - Tailor LaTeX resumes for JD."}


@app.post("/api/resume/update")
async def update_resume(request: ResumeUpdateRequest):
    try:
        updated_latex = await llm_service.update_resume(
            latex_code=request.latex_code,
            job_description=request.job_description,
            update_type=request.update_type
        )
        return {"updated_latex": updated_latex}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/resume/suggestions")
async def get_suggestions(request: SuggestionsRequest):
    """Get list of small edits (description, old_fragment, new_fragment) to match JD."""
    try:
        suggestions = await llm_service.get_suggestions(
            latex_code=request.latex_code,
            job_description=request.job_description,
        )
        return {"suggestions": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/resume/apply-suggestion")
async def apply_suggestion(request: ApplySuggestionRequest):
    """Apply one suggestion by replacing first occurrence of old_fragment with new_fragment."""
    latex = request.latex_code
    old_f = request.old_fragment
    new_f = request.new_fragment
    if old_f not in latex:
        raise HTTPException(status_code=400, detail="old_fragment not found in resume")
    updated = latex.replace(old_f, new_f, 1)
    return {"latex_code": updated}


@app.post("/api/resume/chat")
async def chat(request: ChatRequest):
    """Chat with the LLM about the resume."""
    try:
        history = request.history or []
        reply = await llm_service.chat(
            latex_code=request.latex_code,
            message=request.message,
            history=history,
        )
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class CompileRequest(BaseModel):
    latex_code: str


@app.post("/api/resume/compile")
async def compile_resume(request: CompileRequest):
    """
    Compile LaTeX code to PDF and return PDF path
    """
    try:
        pdf_path = await latex_service.compile_latex(request.latex_code)
        return {"pdf_path": pdf_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/resume/preview/{filename}")
async def get_pdf_preview(filename: str):
    """
    Serve PDF file for preview
    """
    try:
        pdf_path = latex_service.get_pdf_path(filename)
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=404, detail="PDF not found")
        return FileResponse(pdf_path, media_type="application/pdf")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects/save")
async def save_project(request: ProjectSaveRequest):
    """
    Save a resume project (LaTeX code + metadata)
    """
    try:
        project_id = await project_service.save_project(
            name=request.project_name,
            latex_code=request.latex_code,
            job_description=request.job_description
        )
        return {"project_id": project_id, "message": "Project saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects")
async def list_projects():
    """
    List all saved projects
    """
    try:
        projects = await project_service.list_projects()
        return {"projects": projects}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    """
    Get a specific project by ID
    """
    try:
        project = await project_service.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        return project
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/projects/{project_id}")
async def delete_project(project_id: str):
    """
    Delete a project
    """
    try:
        await project_service.delete_project(project_id)
        return {"message": "Project deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects/{project_id}/export/pdf")
async def export_pdf(project_id: str):
    """
    Export project as PDF
    """
    try:
        project = await project_service.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        pdf_path = await latex_service.compile_latex(project["latex_code"])
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=f"{project['name']}.pdf"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects/{project_id}/export/zip")
async def export_zip(project_id: str):
    """
    Export project as ZIP (LaTeX code + assets)
    """
    try:
        zip_path = await project_service.export_project_zip(project_id)
        return FileResponse(
            zip_path,
            media_type="application/zip",
            filename=f"resume_project_{project_id}.zip"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
