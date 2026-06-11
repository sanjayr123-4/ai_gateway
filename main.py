import os
import asyncio
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from google import genai
from google.genai import errors

# Load environment variables from the .env file
load_dotenv()

# Initialize the modern official Gemini Client explicitly
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Initialization Error: GEMINI_API_KEY environment variable is missing or empty in your .env file.")
        client = None
    else:
        client = genai.Client(api_key=api_key)
        print("SUCCESS: Gemini Client initialized successfully.")
except Exception as e:
    print(f"Initialization Error: Could not configure Gemini Client. Details: {e}")
    client = None

# Phase 1: Initialize FastAPI App Engine
app = FastAPI(
    title="AI Inference Gateway",
    description="A professional, asynchronous API gateway wrapping the Gemini LLM engine.",
    version="1.0.0"
)

# --- PHASE 2: PYDANTIC INPUT/OUTPUT VALIDATION SCHEMAS ---

class Query(BaseModel):
    prompt: str = Field(
        default=...,
        description="The core text prompt sent downstream to Gemini."
    )

class InferenceResponse(BaseModel):
    status: str
    response: str

# --- PHASE 1: ROOT HEALTH CHECK ENDPOINT ---

@app.get("/", tags=["Health"])
async def root():
    """
    Root endpoint to instantly verify that the gateway server is live.
    """
    return {
        "status": "online",
        "gateway": "AI Inference Gateway v1.0",
        "engine": "Gemini 2.5 Flash"
    }

# --- PHASES 2 & 3: THE CORE ASYNC GENERATE ENDPOINT ---

@app.post(
    "/generate", 
    response_model=InferenceResponse, 
    tags=["Inference"],
    status_code=status.HTTP_200_OK
)
async def generate_text(query: Query):
    """
    Accepts an input payload, securely routes it asynchronously to Gemini 
    with a strict 30-second processing safety gate, and returns structured JSON.
    """
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Inference client uninitialized. Verify that GEMINI_API_KEY is correctly configured in your .env file."
        )

    # Phase 3: Define strict 30-second timeout configuration limit
    TIMEOUT_LIMIT = 30.0

    try:
        # Offload synchronous network SDK IO safely to an asynchronous worker thread.
        # Enforce our strict timeout constraint using asyncio.wait_for.
        response = await asyncio.wait_for(
            asyncio.to_thread(
                client.models.generate_content,
                model='gemini-2.5-flash',
                contents=query.prompt
            ),
            timeout=TIMEOUT_LIMIT
        )
        
        return InferenceResponse(
            status="success",
            response=response.text
        )

    except asyncio.TimeoutError:
        # Phase 3 Error Mitigation: Route timeout failure handling
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"The upstream model generation failed to return within the target {TIMEOUT_LIMIT} second limit."
        )
        
    except errors.APIError as api_err:
        # Phase 3 Error Mitigation: Catch clear upstream ecosystem faults safely
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Upstream provider connection error: {api_err.message}"
        )
        
    except Exception as e:
        # Global catch-all safety wrapper
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected internal processing anomaly occurred: {str(e)}"
        )
    #http://127.0.0.1:8000/docs#/Inference/generate_text_generate_post