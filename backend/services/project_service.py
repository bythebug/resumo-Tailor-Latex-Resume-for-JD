"""
Project management service for saving/loading resume projects
"""
import os
import json
import uuid
import zipfile
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import aiofiles
from dotenv import load_dotenv

load_dotenv()


class ProjectService:
    def __init__(self):
        self.projects_dir = Path(os.getenv("PROJECTS_DIR", "./storage/projects"))
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.projects_dir / "metadata.json"
        self._ensure_metadata_file()
    
    def _ensure_metadata_file(self):
        """Ensure metadata file exists"""
        if not self.metadata_file.exists():
            async def init_metadata():
                async with aiofiles.open(self.metadata_file, 'w') as f:
                    await f.write(json.dumps({}, indent=2))
            import asyncio
            asyncio.run(init_metadata())
    
    async def save_project(
        self,
        name: str,
        latex_code: str,
        job_description: Optional[str] = None
    ) -> str:
        """
        Save a resume project
        
        Returns:
            Project ID
        """
        project_id = str(uuid.uuid4())
        project_dir = self.projects_dir / project_id
        project_dir.mkdir(exist_ok=True)
        
        # Save LaTeX file
        tex_file = project_dir / "resume.tex"
        async with aiofiles.open(tex_file, 'w') as f:
            await f.write(latex_code)
        
        # Save job description if provided
        if job_description:
            jd_file = project_dir / "job_description.txt"
            async with aiofiles.open(jd_file, 'w') as f:
                await f.write(job_description)
        
        # Update metadata
        metadata = await self._load_metadata()
        metadata[project_id] = {
            "id": project_id,
            "name": name,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "has_job_description": job_description is not None
        }
        await self._save_metadata(metadata)
        
        return project_id
    
    async def get_project(self, project_id: str) -> Optional[Dict]:
        """Get project data"""
        project_dir = self.projects_dir / project_id
        if not project_dir.exists():
            return None
        
        # Load metadata
        metadata = await self._load_metadata()
        if project_id not in metadata:
            return None
        
        project_info = metadata[project_id].copy()
        
        # Load LaTeX code
        tex_file = project_dir / "resume.tex"
        if tex_file.exists():
            async with aiofiles.open(tex_file, 'r') as f:
                project_info["latex_code"] = await f.read()
        
        # Load job description if exists
        jd_file = project_dir / "job_description.txt"
        if jd_file.exists():
            async with aiofiles.open(jd_file, 'r') as f:
                project_info["job_description"] = await f.read()
        
        return project_info
    
    async def list_projects(self) -> List[Dict]:
        """List all projects"""
        metadata = await self._load_metadata()
        projects = []
        
        for project_id, info in metadata.items():
            projects.append({
                "id": project_id,
                "name": info["name"],
                "created_at": info["created_at"],
                "updated_at": info["updated_at"],
                "has_job_description": info.get("has_job_description", False)
            })
        
        # Sort by updated_at descending
        projects.sort(key=lambda x: x["updated_at"], reverse=True)
        return projects
    
    async def delete_project(self, project_id: str):
        """Delete a project"""
        project_dir = self.projects_dir / project_id
        if project_dir.exists():
            import shutil
            shutil.rmtree(project_dir)
        
        # Update metadata
        metadata = await self._load_metadata()
        if project_id in metadata:
            del metadata[project_id]
            await self._save_metadata(metadata)
    
    async def export_project_zip(self, project_id: str) -> str:
        """Export project as ZIP file"""
        project_dir = self.projects_dir / project_id
        if not project_dir.exists():
            raise Exception("Project not found")
        
        zip_path = self.projects_dir / f"{project_id}.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add LaTeX file
            tex_file = project_dir / "resume.tex"
            if tex_file.exists():
                zipf.write(tex_file, "resume.tex")
            
            # Add job description if exists
            jd_file = project_dir / "job_description.txt"
            if jd_file.exists():
                zipf.write(jd_file, "job_description.txt")
            
            # Add metadata
            metadata = await self._load_metadata()
            if project_id in metadata:
                metadata_json = json.dumps(metadata[project_id], indent=2)
                zipf.writestr("metadata.json", metadata_json)
        
        return str(zip_path)
    
    async def _load_metadata(self) -> Dict:
        """Load metadata file"""
        try:
            async with aiofiles.open(self.metadata_file, 'r') as f:
                content = await f.read()
                return json.loads(content) if content else {}
        except:
            return {}
    
    async def _save_metadata(self, metadata: Dict):
        """Save metadata file"""
        async with aiofiles.open(self.metadata_file, 'w') as f:
            await f.write(json.dumps(metadata, indent=2))
