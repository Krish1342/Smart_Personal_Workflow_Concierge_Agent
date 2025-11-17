import os
import requests
from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")


def call_llm(prompt: str, max_tokens: int = 256, temperature: float = 0.2) -> str:
    """
    Call LLM with the given prompt.
    
    If LLM_PROVIDER is "mock" or no API key is set, returns deterministic mock response.
    If LLM_PROVIDER is "groq", calls Groq Chat Completions API.
    If LLM_PROVIDER is "openai", calls OpenAI Chat Completions API.
    
    Args:
        prompt: The prompt to send to the LLM
        max_tokens: Maximum tokens in response
        temperature: Sampling temperature (0-2)
        
    Returns:
        Generated text from LLM
    """
    
    # Mock provider - returns deterministic responses for testing
    if LLM_PROVIDER == "mock" or not LLM_API_KEY:
        if "summarize" in prompt.lower():
            return f"[MOCK SUMMARY] {prompt[:50]}..."
        elif "email" in prompt.lower():
            return "[MOCK EMAIL] Dear recipient, Thank you for your message. Best regards."
        elif "prioritize" in prompt.lower():
            return "high"
        else:
            return f"[MOCK RESPONSE] Generated response for: {prompt[:30]}..."

    # Groq provider
    elif LLM_PROVIDER == "groq":
        try:
            # Groq Chat Completions endpoint (OpenAI-compatible)
            url = "https://api.groq.com/openai/v1/chat/completions"

            headers = {
                "Authorization": f"Bearer {LLM_API_KEY}",
                "Content-Type": "application/json",
            }

            payload = {
                # Model configurable via env; examples: "llama-3.1-8b-instant", "llama-3.1-70b-versatile", "mixtral-8x7b-32768"
                "model": LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": temperature,
            }

            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()

            result = response.json()
            return result["choices"][0]["message"]["content"].strip()

        except requests.exceptions.Timeout:
            return "[ERROR] LLM request timed out"
        except requests.exceptions.RequestException as e:
            # Try to extract server-provided error details
            detail = ""
            status = None
            resp = getattr(e, "response", None)
            if resp is not None:
                try:
                    status = getattr(resp, "status_code", None)
                    data = resp.json()
                    detail = data.get("error", {}).get("message") or getattr(resp, "text", "")
                except Exception:
                    detail = getattr(resp, "text", "")

            # Attempt a fallback model on 400 errors (often model-specific)
            fallback_model = "llama-3.1-8b-instant"
            if status == 400 and LLM_MODEL != fallback_model:
                try:
                    url = "https://api.groq.com/openai/v1/chat/completions"
                    headers = {
                        "Authorization": f"Bearer {LLM_API_KEY}",
                        "Content-Type": "application/json",
                    }
                    payload = {
                        "model": fallback_model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": min(max_tokens, 200),
                        "temperature": temperature,
                    }
                    resp2 = requests.post(url, json=payload, headers=headers, timeout=30)
                    resp2.raise_for_status()
                    res2 = resp2.json()
                    return res2["choices"][0]["message"]["content"].strip()
                except Exception:
                    pass

            return f"[ERROR] LLM request failed: {str(e)} {detail}".strip()
        except (KeyError, IndexError) as e:
            return f"[ERROR] Unexpected LLM response format: {str(e)}"

    # OpenAI provider
    elif LLM_PROVIDER == "openai":
        try:
            # OpenAI Chat Completions endpoint
            url = "https://api.openai.com/v1/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {LLM_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "gpt-3.5-turbo",  # Change to "gpt-4" or other models as needed
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": temperature
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()
            
        except requests.exceptions.Timeout:
            return "[ERROR] LLM request timed out"
        except requests.exceptions.RequestException as e:
            return f"[ERROR] LLM request failed: {str(e)}"
        except (KeyError, IndexError) as e:
            return f"[ERROR] Unexpected LLM response format: {str(e)}"
    
    else:
        return f"[ERROR] Unknown LLM_PROVIDER: {LLM_PROVIDER}"
