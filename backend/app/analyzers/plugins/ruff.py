import json
import asyncio
import tempfile
import os
import sys
import subprocess
from typing import List
from app.analyzers.base import Analyzer
from app.schemas.domain import AnalysisIssue

class RuffAnalyzer(Analyzer):
    @property
    def name(self) -> str:
        return "Ruff"

    async def analyze(self, code: str, file_path: str = "temp.py") -> List[AnalysisIssue]:
        issues = []
        with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w", encoding="utf-8") as f:
            f.write(code)
            temp_path = f.name
            
        try:
            proc = await asyncio.to_thread(
                subprocess.run,
                [sys.executable, "-m", "ruff", "check", "--output-format=json", temp_path],
                capture_output=True,
                text=True
            )
            stdout = proc.stdout
            
            if stdout:
                results = json.loads(stdout)
                for item in results:
                    issues.append(
                        AnalysisIssue(
                            tool="ruff",
                            rule_id=item.get("code", "unknown"),
                            severity="Medium", # Ruff doesn't map severity natively in json
                            line=item["location"]["row"],
                            column=item["location"]["column"],
                            code=item.get("url") or "", # Using code field for URL reference
                            message=item.get("message", ""),
                            category="linting",
                            confidence=1.0
                        )
                    )
        except Exception as e:
            print(f"Ruff execution error: {e}")
        finally:
            os.remove(temp_path)
            
        return issues
