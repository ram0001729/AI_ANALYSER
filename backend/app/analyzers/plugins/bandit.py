import json
import asyncio
import tempfile
import os
import sys
import subprocess
from typing import List
from app.analyzers.base import Analyzer
from app.schemas.domain import AnalysisIssue

class BanditAnalyzer(Analyzer):
    @property
    def name(self) -> str:
        return "Bandit"

    def _map_severity(self, bandit_severity: str) -> str:
        mapping = {
            "HIGH": "High",
            "MEDIUM": "Medium",
            "LOW": "Low",
        }
        return mapping.get(bandit_severity.upper(), "Info")

    async def analyze(self, code: str, file_path: str = "temp.py") -> List[AnalysisIssue]:
        issues = []
        with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w", encoding="utf-8") as f:
            f.write(code)
            temp_path = f.name
            
        try:
            proc = await asyncio.to_thread(
                subprocess.run,
                [sys.executable, "-m", "bandit", "-f", "json", temp_path],
                capture_output=True,
                text=True
            )
            stdout = proc.stdout
            
            if stdout:
                results = json.loads(stdout)
                for item in results.get("results", []):
                    issues.append(
                        AnalysisIssue(
                            tool="bandit",
                            rule_id=item.get("test_id", "unknown"),
                            severity=self._map_severity(item.get("issue_severity", "LOW")),
                            line=item.get("line_number", 1),
                            column=1,
                            code=item.get("code", "").strip(),
                            message=item.get("issue_text", ""),
                            category="security",
                            confidence=item.get("issue_confidence", "HIGH") == "HIGH" and 1.0 or 0.5
                        )
                    )
        except Exception as e:
            print(f"Bandit execution error: {e}")
        finally:
            os.remove(temp_path)
            
        return issues
