from pydantic import BaseModel, Field
from typing import List, Literal, Optional, TypedDict

# 1. AST Metadata Schemas
class FunctionInfo(BaseModel):
    name: str
    start_line: int
    end_line: int
    parameters: List[str]
    return_type: Optional[str] = None
    decorators: List[str] = Field(default_factory=list)
    complexity: int = 1
    docstring: Optional[str] = None

class ClassInfo(BaseModel):
    name: str
    methods: List[FunctionInfo] = Field(default_factory=list)
    base_classes: List[str] = Field(default_factory=list)
    docstring: Optional[str] = None

class ImportInfo(BaseModel):
    module: str
    alias: Optional[str] = None

class ASTMetadata(BaseModel):
    language: str
    imports: List[ImportInfo] = Field(default_factory=list)
    classes: List[ClassInfo] = Field(default_factory=list)
    functions: List[FunctionInfo] = Field(default_factory=list)

# 2. Symbol Table Schemas
class Symbol(BaseModel):
    name: str
    kind: Literal["function", "class", "variable", "import", "parameter"]
    line: int
    scope: str

class SymbolTable(BaseModel):
    symbols: List[Symbol] = Field(default_factory=list)

# 3. Dependency Graph Schemas
class DependencyNode(BaseModel):
    name: str
    depends_on: List[str] = Field(default_factory=list)

class DependencyGraph(BaseModel):
    nodes: List[DependencyNode] = Field(default_factory=list)

# 4. Static Analysis Schemas
class AnalysisIssue(BaseModel):
    tool: str
    rule_id: str
    severity: Literal["Critical", "High", "Medium", "Low", "Info"]
    line: int
    column: int
    code: str
    message: str
    explanation: str = Field(default="No detailed explanation provided.")
    category: str
    suggestion: Optional[str] = None
    improved_code: Optional[str] = None
    related_symbol: Optional[str] = None
    related_function: Optional[str] = None
    confidence: float = 1.0

# 5. Review Context (Aggregated before LLM)
class RepositoryContext(BaseModel):
    repository_name: str
    branch: str
    commit_hash: str
    root_directory: str
    language: str
    changed_files: List[str] = Field(default_factory=list)
    ignored_files: List[str] = Field(default_factory=list)
    git_diff: str = ""
    tags: List[str] = Field(default_factory=list)

class ReviewContext(BaseModel):
    repository: Optional[RepositoryContext] = None
    ast: ASTMetadata
    symbols: SymbolTable
    dependencies: DependencyGraph
    analysis: List[AnalysisIssue] = Field(default_factory=list)

class PromptContext(BaseModel):
    language: str
    changed_functions: List[str] = Field(default_factory=list)
    imports: List[str] = Field(default_factory=list)
    warnings: List[AnalysisIssue] = Field(default_factory=list)
    snippets: List[str] = Field(default_factory=list)
    formatted_prompt: str = ""

# 6. Agent Results (Outputs from LangGraph nodes)
class AgentResult(BaseModel):
    agent: str
    score: int
    issues: List[AnalysisIssue] = Field(default_factory=list)
    summary: str
    confidence: float
    execution_time_ms: int

class ReviewReport(BaseModel):
    score: int = Field(description="Code quality score out of 100")
    summary: str = Field(description="High level summary of the entire review")
    severity: str = Field(description="Overall severity of the code")
    all_issues: List[AnalysisIssue] = Field(default_factory=list, description="Aggregated issues from all agents")

class CodeReviewState(TypedDict):
    review_id: str
    code: str
    language: str
    context: ReviewContext
    prompt_context: Optional[PromptContext]
    security_feedback: Optional[AgentResult]
    performance_feedback: Optional[AgentResult]
    architecture_feedback: Optional[AgentResult]
    planner_feedback: Optional[AgentResult]
    documentation_feedback: Optional[AgentResult]
    testing_feedback: Optional[AgentResult]
    refactoring_feedback: Optional[AgentResult]
    final_report: Optional[ReviewReport]

