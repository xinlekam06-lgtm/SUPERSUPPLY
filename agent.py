import os
import json
import pandas as pd
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Initialize Gemini Client
# We allow it to fail gracefully if no API key is provided, so the web interface still loads
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None
MODEL_NAME = "gemini-2.5-flash"

class Requirement(BaseModel):
    product_needed: str = Field(description="The generic name of the product needed")
    max_price: float = Field(description="The maximum acceptable price per unit")
    max_lead_time_days: int = Field(description="The maximum acceptable lead time in days")

class SelectedSupplier(BaseModel):
    product_name: str
    price: float
    lead_time: int
    supplier_gmail: str
    match_score: int = Field(description="A score from 1 to 100 on how well it fits")
    reasoning: str

class EmailAction(BaseModel):
    summary: str
    email_body: str
    recipient_email: str

def agent_1_extract(instruction: str) -> dict:
    """Agent 1: Extracts constraints from user instructions."""
    if not client:
        return {"product_needed": "Widget", "max_price": 50.0, "max_lead_time_days": 7}
        
    prompt = f"Extract the required product, maximum price, and maximum lead time from the following instruction:\n\n{instruction}"
    
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Requirement,
            temperature=0.1
        )
    )
    return json.loads(response.text)

def agent_2_match(requirements: dict, csv_path: str = "suppliers.csv") -> dict:
    """Agent 2: Reads the CSV and decides the best supplier."""
    df = pd.read_csv(csv_path)
    csv_data_str = df.to_csv(index=False)
    
    if not client:
        return {
            "product_name": "Widget",
            "price": 45.0,
            "lead_time": 3,
            "supplier_gmail": "supplierC@gmail.com",
            "match_score": 95,
            "reasoning": "Mock evaluation: Best fit on price and lead time."
        }
        
    prompt = f"""
    You are a supply chain matching agent.
    User Requirements (JSON):
    {json.dumps(requirements)}
    
    Available Suppliers Data (CSV):
    {csv_data_str}
    
    Evaluate the CSV and select the single best product and supplier that meets the user's requirements.
    Prioritize fulfilling the requirements, then look for the most competitive price and fastest lead time.
    """
    
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=SelectedSupplier,
            temperature=0.2
        )
    )
    return json.loads(response.text)

def agent_3_email(decision: dict) -> dict:
    """Agent 3: Summarizes and drafts the email."""
    if not client:
        return {
            "summary": "We selected the Widget from supplierC for $45 (3 days delivery).",
            "email_body": "Hello,\nWe would like to order Widgets.\nPlease confirm availability.\n\nBest regards,\nSupply Chain Team",
            "recipient_email": "supplierC@gmail.com"
        }
        
    prompt = f"""
    You are a supply chain communication agent.
    We have selected the following supplier based on our evaluation:
    {json.dumps(decision, indent=2)}
    
    Task:
    1. Write a brief summary of the decision.
    2. Draft a professional email to the chosen supplier's Gmail to initiate the purchase process. Mention the product, price, and expected lead time. 
    """
    
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=EmailAction,
            temperature=0.4
        )
    )
    return json.loads(response.text)
