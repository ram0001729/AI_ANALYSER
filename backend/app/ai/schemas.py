from pydantic import BaseModel, Field
from typing import List

class CodeIssue(BaseModel):
    line: int | None = Field(description="Line number of the issue, if applicable")
    severity: str = Field(description="Critical, High, Medium, Low, or Info")
    description: str = Field(description="Detailed description of the issue")
    suggestion: str = Field(description="Suggested code fix or refactoring")

class ReviewReport(BaseModel):
    score: int = Field(description="Code quality score out of 100")
    bugs: List[CodeIssue] = Field(default_factory=list, description="List of detected bugs")
    security: List[CodeIssue] = Field(default_factory=list, description="List of security vulnerabilities")
    performance: List[CodeIssue] = Field(default_factory=list, description="List of performance bottlenecks")
    architecture: List[CodeIssue] = Field(default_factory=list, description="Architecture & design pattern feedback")
    tests: List[CodeIssue] = Field(default_factory=list, description="Testing suggestions or missing coverage")
    refactor: List[CodeIssue] = Field(default_factory=list, description="Refactoring suggestions for clean code")
    summary: str = Field(description="High level summary of the entire review")
    fixed_code: str | None = Field(description="The complete refactored file content if requested")
    severity: str = Field(description="Overall severity of the code: Critical, High, Medium, Low, Info")
