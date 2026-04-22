import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Supply Chain Multi-Agent System")

# Mount the static directory for CSS and JS
# We will serve the index.html from the root path
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

from agents import agent_1_extract, agent_2_match, agent_3_email

# Placeholder for Agent API
class InstructionRequest(BaseModel):
    instruction: str

@app.post("/api/run-agents")
async def run_agents(req: InstructionRequest):
    try:
        # Agent 1 processes the requirement
        req_data = agent_1_extract(req.instruction)
        
        # Agent 2 matches with suppliers
        decision_data = agent_2_match(req_data)
        
        # Agent 3 generates summary and email
        final_action = agent_3_email(decision_data)
        
        return {
            "status": "success",
            "message": "Agents executed successfully",
            "data": {
                "agent1_output": req_data,
                "agent2_output": decision_data,
                "agent3_output": final_action
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "detail": str(e)
        }

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.1.1", port=8000, reload=True)
