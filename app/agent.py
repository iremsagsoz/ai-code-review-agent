from pathlib import Path
from typing import List, Dict
from app.analyzer import analyze_code


class CodeReviewAgent:
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)

        self.ignored_dirs = {
            "venv",
            ".venv",
            "__pycache__",
            ".git",
            ".idea",
            ".vscode",
            "htmlcov",
            "node_modules",
        }

    def scan_project(self) -> Dict:
        if not self.project_path.exists():
            raise ValueError("Proje klasörü bulunamadı.")

        if not self.project_path.is_dir():
            raise ValueError("Verilen path bir klasör olmalı.")

        python_files = self.find_python_files()

        return {
            "project_path": str(self.project_path),
            "total_python_files": len(python_files),
            "python_files": python_files,
            "agent_steps": [
                "Project scan started",
                f"{len(python_files)} Python file found",
                "Ignored unnecessary folders",
                "Project scan completed",
            ],
        }

    def find_python_files(self) -> List[Dict]:
        python_files = []

        for file_path in self.project_path.rglob("*.py"):
            if self._should_ignore(file_path):
                continue

            python_files.append({
                "file_name": file_path.name,
                "relative_path": str(file_path.relative_to(self.project_path)),
                "absolute_path": str(file_path),
                "file_size": file_path.stat().st_size,
                "file_type": self._detect_file_type(file_path),
            })

        return python_files

    def analyze_project(self) -> Dict:
        scan_result = self.scan_project()
        analysis_results = []

        for file_info in scan_result["python_files"][:1]:
            file_path = Path(file_info["absolute_path"])

            try:
                code = file_path.read_text(encoding="utf-8")

                result = analyze_code(
                    code=code,
                    filename=file_info["relative_path"]
                )

                analysis_results.append({
                    "file_name": file_info["file_name"],
                    "relative_path": file_info["relative_path"],
                    "file_type": file_info["file_type"],
                    "file_size": file_info["file_size"],
                    "summary": result.summary,
                    "suggestions": result.suggestions,
                    "issues": result.issues,
                    "security_concerns": result.security_concerns,
                    "timestamp": result.timestamp.isoformat(),
                    "status": "success"
                })

            except Exception as e:
                analysis_results.append({
                    "file_name": file_info["file_name"],
                    "relative_path": file_info["relative_path"],
                    "file_type": file_info["file_type"],
                    "file_size": file_info["file_size"],
                    "error": str(e),
                    "status": "failed"
                })

        return {
            "project_path": scan_result["project_path"],
            "total_python_files": scan_result["total_python_files"],
            "analyzed_files": len(analysis_results),
            "successful_files": len([r for r in analysis_results if r["status"] == "success"]),
            "failed_files": len([r for r in analysis_results if r["status"] == "failed"]),
            "results": analysis_results,
            "agent_steps": scan_result["agent_steps"] + [
                "File analysis started",
                f"{len(analysis_results)} files processed",
                "Project analysis completed"
            ]
        }

    def _should_ignore(self, file_path: Path) -> bool:
        return any(part in self.ignored_dirs for part in file_path.parts)

    def _detect_file_type(self, file_path: Path) -> str:
        name = file_path.name.lower()

        if name.startswith("test_") or name.endswith("_test.py"):
            return "test"

        if "model" in name:
            return "model"

        if "main" in name:
            return "main"

        if "storage" in name:
            return "storage"

        if "analyzer" in name:
            return "analyzer"

        return "source"