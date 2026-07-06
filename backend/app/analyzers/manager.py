from typing import List
from app.analyzers.base import Analyzer
from app.schemas.domain import AnalysisIssue

class AnalyzerManager:
    def __init__(self):
        self._plugins: List[Analyzer] = []

    def register(self, analyzer: Analyzer):
        self._plugins.append(analyzer)

    async def run_all(self, code: str, language: str = "python") -> List[AnalysisIssue]:
        issues = []
        ext_map = {"python": "py", "javascript": "js", "java": "java", "c": "c", "cpp": "cpp"}
        file_path = f"temp.{ext_map.get(language, 'txt')}"
        
        for plugin in self._plugins:
            # Skip Python-specific analyzers if language is not python
            if language != "python" and plugin.name in ["ruff", "bandit", "radon"]:
                continue
                
            try:
                plugin_issues = await plugin.analyze(code, file_path)
                issues.extend(plugin_issues)
            except Exception as e:
                # Log the error and continue
                print(f"Analyzer {plugin.name} failed: {e}")
        return issues
