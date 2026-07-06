from app.schemas.domain import ReviewContext
import json

class PromptBuilder:
    @staticmethod
    def build_context(code: str, language: str, context: ReviewContext) -> str:
        """Serializes the codebase context into a format the LLM can understand."""
        
        # Serialize the AST Metadata
        ast_json = context.ast.model_dump_json(indent=2)
        
        # Format the static analysis issues
        issues_text = ""
        for issue in context.analysis:
            issues_text += f"- [{issue.severity}] Line {issue.line}: {issue.message} ({issue.tool})\n"
            
        # Retrieve RAG context from Qdrant
        from app.services.qdrant_service import qdrant_service
        try:
            rag_results = qdrant_service.search_context(query=code, limit=3)
            rag_text = ""
            for res in rag_results:
                rag_text += f"\n--- {res.get('file_path')} ---\n{res.get('content')}\n"
            if not rag_text:
                rag_text = "No related repository context found."
        except Exception as e:
            rag_text = f"Failed to retrieve context: {str(e)}"
            
        prompt = f"""
Here is the code to review ({language}):

```
{code}
```

### Static Analysis Findings:
{issues_text}

### Related Repository Context (RAG):
{rag_text}

### AST & Code Structure Metadata:
```json
{ast_json}
```
"""
        return prompt
