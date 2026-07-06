from app.schemas.domain import CodeReviewState, ReviewContext, ReviewReport, AnalysisIssue, PromptContext
from app.parsers.shared.base import ASTBuilderFactory
from app.analyzers.manager import AnalyzerManager
from app.analyzers.plugins.ruff import RuffAnalyzer
from app.analyzers.plugins.bandit import BanditAnalyzer
from app.analyzers.plugins.radon import RadonAnalyzer
import app.parsers.python.parser  # This triggers the parser registration
import app.parsers.javascript.parser # Register JavaScript parser
import app.parsers.java.parser
import app.parsers.c.parser
import app.parsers.cpp.parser
from app.ai.graph.builder import build_review_graph
from app.ai.context.builder import PromptBuilder
import uuid

class ReviewService:
    def __init__(self):
        self.analyzer_manager = AnalyzerManager()
        self.analyzer_manager.register(RuffAnalyzer())
        self.analyzer_manager.register(BanditAnalyzer())
        self.analyzer_manager.register(RadonAnalyzer())

    async def execute_review(self, code: str, language: str) -> ReviewReport:
        # 1. Parse AST
        parser = ASTBuilderFactory.get_parser(language)
        ast_metadata = parser.parse(code)

        # 2. Run Static Analysis
        analysis_issues = await self.analyzer_manager.run_all(code, language)

        # 3. Build ReviewContext
        context = ReviewContext(
            ast=ast_metadata,
            symbols={"symbols": []}, # Mock for now
            dependencies={"nodes": []}, # Mock for now
            analysis=analysis_issues
        )
        
        prompt = PromptBuilder.build_context(code, language, context)
        
        prompt_context = PromptContext(
            language=language,
            formatted_prompt=prompt
        )
        
        # Initialize LangGraph state
        initial_state: CodeReviewState = {
            "review_id": str(uuid.uuid4()),
            "code": code,
            "language": language,
            "context": context,
            "prompt_context": prompt_context,
            "security_feedback": None,
            "performance_feedback": None,
            "architecture_feedback": None,
            "final_report": None
        }
        
        # Execute LangGraph pipeline (parallel nodes)
        graph = build_review_graph()
        final_state = await graph.ainvoke(initial_state)
        
        # Return the aggregated final report
        return final_state["final_report"]

    async def execute_review_stream(self, code: str, language: str):
        # 1. Parse AST
        parser = ASTBuilderFactory.get_parser(language)
        ast_metadata = parser.parse(code)

        yield {"type": "progress", "message": "AST Parsed. Running Static Analysis..."}

        # 2. Run Static Analysis
        analysis_issues = await self.analyzer_manager.run_all(code, language)
        
        yield {"type": "progress", "message": f"Static Analysis Complete: Found {len(analysis_issues)} issues. Starting AI Agents..."}

        # 3. Build ReviewContext
        context = ReviewContext(
            ast=ast_metadata,
            symbols={"symbols": []},
            dependencies={"nodes": []},
            analysis=analysis_issues
        )
        
        prompt = PromptBuilder.build_context(code, language, context)
        
        prompt_context = PromptContext(
            language=language,
            formatted_prompt=prompt
        )
        
        initial_state: CodeReviewState = {
            "review_id": str(uuid.uuid4()),
            "code": code,
            "language": language,
            "context": context,
            "prompt_context": prompt_context,
            "security_feedback": None,
            "performance_feedback": None,
            "architecture_feedback": None,
            "final_report": None
        }
        
        graph = build_review_graph()
        
        # Stream the LangGraph execution
        async for output in graph.astream(initial_state):
            # Output is a dict mapping node names to their output state
            for node_name, state_update in output.items():
                if node_name != "manager":
                    yield {"type": "progress", "message": f"{node_name} completed analysis."}
                if node_name == "manager":
                    yield {"type": "progress", "message": "Aggregating final report..."}
                    report = state_update["final_report"]
                    yield {
                        "type": "result",
                        "score": report.score,
                        "severity": report.severity,
                        "summary": report.summary,
                        "all_issues": [issue.dict() for issue in report.all_issues]
                    }
                    return
