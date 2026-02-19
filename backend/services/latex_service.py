"""
LaTeX compilation service
"""
import os
import subprocess
import uuid
import aiofiles
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class LatexService:
    def __init__(self):
        self.temp_dir = Path(os.getenv("TEMP_DIR", "./storage/temp"))
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    async def compile_latex(self, latex_code: str) -> str:
        """
        Compile LaTeX code to PDF
        
        Args:
            latex_code: LaTeX source code
        
        Returns:
            Path to generated PDF file
        """
        # Generate unique filename
        file_id = str(uuid.uuid4())
        tex_file = self.temp_dir / f"{file_id}.tex"
        pdf_file = self.temp_dir / f"{file_id}.pdf"
        
        # Write LaTeX code to file
        async with aiofiles.open(tex_file, 'w') as f:
            await f.write(latex_code)
        
        try:
            # Compile LaTeX to PDF
            # Using pdflatex with non-interactive mode
            result = subprocess.run(
                [
                    "pdflatex",
                    "-interaction=nonstopmode",
                    "-output-directory", str(self.temp_dir),
                    str(tex_file)
                ],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                error_output = result.stderr or result.stdout
                raise Exception(f"LaTeX compilation failed: {error_output}")
            
            if not pdf_file.exists():
                raise Exception("PDF file was not generated")
            
            return str(pdf_file)
            
        except subprocess.TimeoutExpired:
            raise Exception("LaTeX compilation timed out")
        except FileNotFoundError:
            raise Exception("pdflatex not found. Please install LaTeX distribution (e.g., TeX Live)")
        except Exception as e:
            raise Exception(f"Compilation error: {str(e)}")
        finally:
            # Clean up auxiliary files
            self._cleanup_aux_files(file_id)
    
    def get_pdf_path(self, filename: str) -> str:
        """Get full path to PDF file"""
        return str(self.temp_dir / filename)
    
    def _cleanup_aux_files(self, file_id: str):
        """Clean up LaTeX auxiliary files"""
        aux_extensions = ['.aux', '.log', '.out', '.fdb_latexmk', '.fls', '.synctex.gz']
        for ext in aux_extensions:
            aux_file = self.temp_dir / f"{file_id}{ext}"
            if aux_file.exists():
                try:
                    aux_file.unlink()
                except:
                    pass
