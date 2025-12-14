import os
from openai import OpenAI
from django.conf import settings
from typing import List, Dict, Any, Tuple
import json

# Initialize the OpenAI client globally using the API key from environment variables
# Note: Ensure OPENAI_API_KEY is loaded in settings.py via python-dotenv
try:
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
except AttributeError:
    # Fallback/Error if key is not configured, helpful during initial setup
    client = None

def call_llm(
    model_name: str, 
    messages: List[Dict[str, str]], 
    temperature: float = 0.7, 
    json_mode: bool = False
) -> Tuple[str, Dict[str, Any]]:
    """
    Calls the LLM API, supporting optional structured JSON output.
    Returns a tuple of (response_text, usage_data).
    """
    usage_data = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    if not client:
        # Failsafe for missing API key
        return "LLM API key is not configured.", usage_data

    print(f" [LIVE LLM CALL] Model: {model_name} | JSON Mode: {json_mode}")

    # Prepare request parameters
    params = {
        "model": model_name,
        "messages": messages,
        "temperature": temperature,
    }

    # Enable JSON response format for the Manager Agent
    if json_mode:
        params['response_format'] = {"type": "json_object"}
        # IMPORTANT: Add explicit instruction to the model to output JSON
        if messages[0]['role'] == 'system':
            messages[0]['content'] += "\n\nCRITICAL: You MUST respond ONLY with a single JSON object that conforms to the required schema."


    try:
        # Call the OpenAI API
        response = client.chat.completions.create(**params)
        
        if response.choices and response.choices[0].message:
            # Extract usage data
            if response.usage:
                usage_data = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }

            return response.choices[0].message.content, usage_data
        
        return "ERROR: Empty response from LLM.", usage_data

    except Exception as e:
        print(f"LLM API Call Failed: {e}")
        # Return an error message but keep usage data as empty dict
        raise Exception(f"LLM API Error: {str(e)}")