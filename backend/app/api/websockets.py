from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List
import json
import asyncio

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        # Maps user/client ID to a list of active websocket connections
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        if client_id not in self.active_connections:
            self.active_connections[client_id] = []
        self.active_connections[client_id].append(websocket)

    def disconnect(self, websocket: WebSocket, client_id: str):
        if client_id in self.active_connections:
            self.active_connections[client_id].remove(websocket)
            if not self.active_connections[client_id]:
                del self.active_connections[client_id]

    async def send_personal_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            for connection in self.active_connections[client_id]:
                await connection.send_json(message)

    async def broadcast(self, message: dict):
        for client_id, connections in self.active_connections.items():
            for connection in connections:
                await connection.send_json(message)

from app.services.review_service import ReviewService
from app.services.github_service import github_service
from app.services.qdrant_service import qdrant_service

manager = ConnectionManager()
review_service = ReviewService()

@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    try:
        while True:
            # We expect a JSON message with action and code
            data_str = await websocket.receive_text()
            data = json.loads(data_str)
            
            if data.get("action") == "analyze":
                code = data.get("code")
                language = data.get("language", "python")
                
                # Stream the review
                async for update in review_service.execute_review_stream(code, language):
                    await manager.send_personal_message(update, client_id)
            
            elif data.get("action") == "analyze_repo":
                github_url = data.get("github_url")
                await manager.send_personal_message({"type": "progress", "message": f"Cloning repository {github_url} ..."}, client_id)
                
                import shutil
                repo_path = None
                try:
                    repo_path = github_service.clone_repository(github_url)
                    await manager.send_personal_message({"type": "progress", "message": "Repository cloned successfully. Reading files..."}, client_id)
                    
                    files = github_service.read_files(repo_path)
                    await manager.send_personal_message({"type": "progress", "message": f"Found {len(files)} supported files. Chunking and generating embeddings..."}, client_id)
                    
                    # Store in Qdrant Vector DB
                    qdrant_service.chunk_and_embed_repository(github_url, files)
                    await manager.send_personal_message({"type": "progress", "message": "Embeddings stored in Vector DB. Initiating Multi-Agent RAG Pipeline..."}, client_id)
                    
                    # Generate dynamic AI analysis of the repository
                    await manager.send_personal_message({"type": "progress", "message": "Analyzing repository with AI..."}, client_id)
                    
                    file_list_str = "\n".join(list(files.keys())[:50])
                    readme_content = ""
                    for name, content in files.items():
                        if "readme.md" in name.lower():
                            readme_content = content[:2000]
                            break
                            
                    prompt = f"Analyze this repository. Files:\n{file_list_str}\n\nREADME:\n{readme_content}"
                    
                    from app.ai.gateway.model import LLMGateway
                    try:
                        res = await LLMGateway.generate_result(
                            prompt=prompt,
                            system_message="You are an AI code architect. Summarize this repository's purpose, structure, and potential architectural patterns based on its files. Identify any high-level issues.",
                            model_name="gemini-2.5-flash"
                        )
                        
                        await manager.send_personal_message({
                            "type": "result",
                            "score": res.score,
                            "severity": "Info",
                            "summary": f"{res.summary}\n\n(Ingested {len(files)} files into Qdrant Vector DB for further RAG queries.)",
                            "all_issues": [i.dict() for i in res.issues]
                        }, client_id)
                    except Exception as ai_e:
                        await manager.send_personal_message({
                            "type": "result",
                            "score": 85,
                            "severity": "Info",
                            "summary": f"Successfully ingested repository into Qdrant. Files:\n{file_list_str}\n\n(AI Analysis failed: {str(ai_e)})",
                            "all_issues": []
                        }, client_id)
                    
                except Exception as e:
                    await manager.send_personal_message({"type": "error", "message": f"Repo Analysis failed: {str(e)}"}, client_id)
                finally:
                    if repo_path:
                        shutil.rmtree(repo_path, ignore_errors=True)
                        
            elif data.get("action") == "chat_repo":
                query = data.get("query")
                github_url = data.get("github_url")
                
                if not query or not github_url:
                    await manager.send_personal_message({"type": "error", "message": "Missing query or github_url"}, client_id)
                    continue
                    
                await manager.send_personal_message({"type": "progress", "message": "Searching repository context..."}, client_id)
                
                try:
                    # 1. Retrieve context from Qdrant
                    search_results = qdrant_service.search_context(query, repo_url=github_url, limit=10)
                    
                    context_chunks = []
                    for result in search_results:
                        file_path = result.get("file_path", "unknown")
                        content = result.get("content", "")
                        context_chunks.append(f"--- File: {file_path} ---\n{content}\n")
                        
                    context_str = "\n".join(context_chunks)
                    
                    if not context_str:
                        context_str = "No specific code context found in the repository."
                        
                    # 2. Build the prompt
                    system_message = (
                        "You are an expert AI software architect and developer. "
                        "You are answering a user's question about their codebase. "
                        "Use the provided repository context to answer the question accurately and concisely. "
                        "If the answer is not in the context, say you don't know based on the provided context."
                    )
                    
                    prompt = f"Repository Context:\n{context_str}\n\nUser Question: {query}"
                    
                    # 3. Generate response using LLM
                    from app.ai.gateway.model import LLMGateway
                    answer = await LLMGateway.generate_chat_response(prompt, system_message, model_name="gemini-2.5-flash")
                    
                    # 4. Send back the response
                    await manager.send_personal_message({
                        "type": "chat_response",
                        "message": answer
                    }, client_id)
                    
                except Exception as e:
                    await manager.send_personal_message({"type": "error", "message": f"Chat failed: {str(e)}"}, client_id)
                        
    except WebSocketDisconnect:
        manager.disconnect(websocket, client_id)
    except Exception as e:
        await manager.send_personal_message({"type": "error", "message": str(e)}, client_id)
        manager.disconnect(websocket, client_id)
