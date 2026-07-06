import json
import asyncio
import tempfile
import os
import sys
import subprocess
from typing import List
from app.analyzers.base import Analyzer
from app.schemas.domain import AnalysisIssue

class RadonAnalyzer(Analyzer):
    @property
    def name(self) -> str:
        return "Radon"

    def _map_complexity_to_severity(self, rank: str) -> str:
        if rank in ("F", "E"):
            return "High"
        elif rank in ("D", "C"):
            return "Medium"
        elif rank == "B":
            return "Low"
        return "Info"

    async def analyze(self, code: str, file_path: str = "temp.py") -> List[AnalysisIssue]:
        issues = []
        with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w", encoding="utf-8") as f:
            f.write(code)
            temp_path = f.name
            
        try:
            proc = await asyncio.to_thread(
                subprocess.run,
                [sys.executable, "-m", "radon", "cc", "-j", temp_path],
                capture_output=True,
                text=True
            )
            stdout = proc.stdout
            
            if stdout:
                results = json.loads(stdout)
                file_results = results.get(temp_path, [])
                
                if isinstance(file_results, dict) and "error" in file_results:
                    # Radon encountered a syntax error parsing the file
                    issues.append(
                        AnalysisIssue(
                            tool="radon",
                            rule_id="SyntaxError",
                            severity="High",
                            line=1,
                            column=1,
                            code="",
                            message=file_results["error"],
                            category="complexity",
                            confidence=1.0
                        )
                    )
                else:
                    for item in file_results:
                        if item.get("rank", "A") not in ("A", "B"):
                            issues.append(
                                AnalysisIssue(
                                    tool="radon",
                                    rule_id="ComplexCode",
                                    severity="Medium" if item.get("rank") == "C" else "High",
                                    line=item.get("lineno", 1),
                                    column=item.get("col_offset", 0),
                                    code="",
                                    message=f"Function '{item.get('name', 'unknown')}' has high cyclomatic complexity ({item.get('complexity', 0)})",
                                    category="complexity",
                                    confidence=1.0
                                )
                            )
        except Exception as e:
            print(f"Radon execution error: {e}")
        finally:
            os.remove(temp_path)
            
        return issues
