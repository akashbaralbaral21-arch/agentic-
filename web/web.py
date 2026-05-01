from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import logging
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Allow importing test_tavily.py from parent folder
sys.path.append(str(Path(__file__).parent.parent))

# Import from your working agent
from agent.test_tavily import client, tavily  # Groq client and Tavily client

app = FastAPI(
    title="Research Agent API",
    description="Your test_tavily agent now available as Web API",
    version="0.1"
)

logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class QueryRequest(BaseModel):
    query: str

class AgentResponse(BaseModel):
    query: str
    answer: str
    status: str = "success"

@app.get("/")
async def home():
    return {"message": "✅ Research Agent API is running", "test": "Go to /docs"}

@app.post("/research", response_model=AgentResponse)
async def research(request: QueryRequest):
    logging.info(f"Query received: {request.query}")
    
    try:
        # Using Tavily to search (you can later improve by calling Grok too)
        search_result = tavily.search(request.query, max_results=5)
        
        # Simple answer for now
        results_text = "\n\n".join([
            f"Source {i+1}: {r.get('title', 'No title')} - {r.get('content', '')[:300]}..." 
            for i, r in enumerate(search_result.get("results", []))
        ])
        
        final_answer = f"Research results for: **{request.query}**\n\n{results_text}"

        return AgentResponse(
            query=request.query,
            answer=final_answer
        )

    except Exception as e:
        logging.error(f"Error: {e}")
        raise HTTPException(status_code=500, detail="Something went wrong on server")

@app.get("/health")
async def health():
    return {"status": "healthy"}