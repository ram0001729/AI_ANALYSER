from abc import ABC, abstractmethod
from typing import List
from app.schemas.domain import AnalysisIssue

class Analyzer(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the analyzer tool"""
        pass

    @abstractmethod
    async def analyze(self, code: str, file_path: str = "temp.py") -> List[AnalysisIssue]:
        """Run static analysis and return standardized AnalysisIssue objects"""
        pass
