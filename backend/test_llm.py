import asyncio
from app.ai.gateway.model import LLMGateway

async def main():
    res = await LLMGateway.generate_result("def test(): pass", "Analyze this", "gemini-2.5-flash")
    print(res)

if __name__ == "__main__":
    asyncio.run(main())
