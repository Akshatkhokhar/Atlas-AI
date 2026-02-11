import json
import time
import logging
import requests
from typing import Dict, List
from app.models.conflict_resolution import ContradictionAnalysisResponse, RedundancyAnalysisResponse

# Set up logging
logger = logging.getLogger(__name__)


class LLMAPIError(Exception):
    """Custom exception for LLM API errors."""
    pass


class LLMClient:
    """
    Client for interacting with OpenRouter API.
    Uses direct HTTP requests instead of OpenAI SDK.
    """
    
    OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
    
    def __init__(self, api_key: str, model: str = "openai/gpt-4o-mini"):
        """
        Initialize the LLM client.
        
        Args:
            api_key: OpenRouter API key
            model: Model name to use (format: provider/model-name)
        """
        self.api_key = api_key
        self.model = model
        logger.info(f"Initialized OpenRouter client with model: {model}")
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get headers for OpenRouter API requests.
        
        Returns:
            Dictionary of HTTP headers
        """
        return {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "Atlas AI",
            "Content-Type": "application/json"
        }
    
    def _call_llm(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 500,  # Reduced from 800 for faster responses
        json_mode: bool = False
    ) -> str:
        """
        Make a request to OpenRouter API.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
            json_mode: If True, request JSON response format
            
        Returns:
            Response content as string
            
        Raises:
            LLMAPIError: If API call fails
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        # Add JSON mode if requested (OpenRouter supports this for compatible models)
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        
        max_retries = 2  # Reduced from 3 for faster failure
        base_delay = 0.5  # Reduced from 1 second
        
        for attempt in range(max_retries):
            try:
                logger.info(f"OpenRouter API call attempt {attempt + 1}/{max_retries}")
                
                response = requests.post(
                    self.OPENROUTER_URL,
                    headers=self._get_headers(),
                    json=payload,
                    timeout=15  # Reduced from 30 seconds
                )
                
                # Check for successful response
                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    logger.info("OpenRouter API call successful")
                    return content
                
                # Handle error responses
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
                error_message = error_data.get('error', {}).get('message', response.text)
                
                logger.error(f"OpenRouter API error (status {response.status_code}): {error_message}")
                
                # Handle rate limits with retry
                if response.status_code == 429:
                    if attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        logger.info(f"Rate limited. Retrying in {delay} seconds...")
                        time.sleep(delay)
                        continue
                    else:
                        raise LLMAPIError(f"Rate limit exceeded: {error_message}")
                
                # Handle other errors
                raise LLMAPIError(f"API error (status {response.status_code}): {error_message}")
                
            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout on attempt {attempt + 1}")
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    raise LLMAPIError("Request timeout after retries")
            
            except requests.exceptions.RequestException as e:
                logger.error(f"Request exception: {str(e)}")
                raise LLMAPIError(f"Request failed: {str(e)}")
            
            except (KeyError, json.JSONDecodeError) as e:
                logger.error(f"Failed to parse response: {str(e)}")
                raise LLMAPIError(f"Invalid response format: {str(e)}")
            
            except LLMAPIError:
                raise
            
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                raise LLMAPIError(f"Unexpected error: {str(e)}")
        
        raise LLMAPIError("Max retries exceeded")
    
    def analyze_message(
        self,
        system_prompt: str,
        user_message: str,
        json_mode: bool = True,
        temperature: float = None
    ):
        """
        Sends message to LLM for analysis.
        
        Args:
            system_prompt: The system prompt defining behavior
            user_message: The user message to analyze
            json_mode: If True, expects JSON response. If False, returns plain text.
            temperature: Optional temperature override. If None, uses 0.0 for JSON mode, 0.2 for text mode.
            
        Returns:
            Parsed JSON response as dict (if json_mode=True) or plain text string (if json_mode=False)
            
        Raises:
            LLMAPIError: If API call fails
            json.JSONDecodeError: If response is not valid JSON (only in json_mode)
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        # Determine temperature
        if temperature is None:
            temperature = 0.0 if json_mode else 0.2
        
        content = self._call_llm(
            messages=messages,
            temperature=temperature,
            max_tokens=500,
            json_mode=json_mode
        )
        
        # Parse JSON if in JSON mode
        if json_mode:
            try:
                result = json.loads(content)
                logger.info("LLM API call successful (JSON mode)")
                return result
            except json.JSONDecodeError as e:
                logger.error(f"LLM returned invalid JSON: {str(e)}")
                raise json.JSONDecodeError(f"LLM returned invalid JSON: {str(e)}", e.doc, e.pos)
        else:
            logger.info("LLM API call successful (text mode)")
            return content
    
    def analyze_contradiction(self, prompt: str) -> ContradictionAnalysisResponse:
        """
        Analyze if a new memory contradicts existing memories.
        
        Args:
            prompt: Formatted prompt with new and existing memories
            
        Returns:
            ContradictionAnalysisResponse with analysis results
            
        Raises:
            LLMAPIError: If API call fails
        """
        max_retries = 3
        base_delay = 1
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Contradiction analysis attempt {attempt + 1}/{max_retries}")
                
                messages = [
                    {"role": "system", "content": "You are a memory contradiction analyzer. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ]
                
                content = self._call_llm(
                    messages=messages,
                    temperature=0.0,
                    max_tokens=800,
                    json_mode=True
                )
                
                result = json.loads(content)
                
                # Parse into Pydantic model
                analysis = ContradictionAnalysisResponse(**result)
                logger.info(f"Contradiction analysis complete: {analysis.has_contradiction}")
                return analysis
                
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Invalid response format: {str(e)}")
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    time.sleep(delay)
                else:
                    raise LLMAPIError(f"Invalid response format: {str(e)}")
            
            except LLMAPIError:
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    raise
            
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                raise LLMAPIError(f"Contradiction analysis failed: {str(e)}")
        
        raise LLMAPIError("Max retries exceeded")
    
    def analyze_redundancy(self, prompt: str) -> RedundancyAnalysisResponse:
        """
        Analyze if a new memory is redundant with existing memories.
        
        Args:
            prompt: Formatted prompt with new and existing memories
            
        Returns:
            RedundancyAnalysisResponse with analysis results
            
        Raises:
            LLMAPIError: If API call fails
        """
        max_retries = 3
        base_delay = 1
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Redundancy analysis attempt {attempt + 1}/{max_retries}")
                
                messages = [
                    {"role": "system", "content": "You are a memory redundancy analyzer. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ]
                
                content = self._call_llm(
                    messages=messages,
                    temperature=0.0,
                    max_tokens=800,
                    json_mode=True
                )
                
                result = json.loads(content)
                
                # Parse into Pydantic model
                analysis = RedundancyAnalysisResponse(**result)
                logger.info(f"Redundancy analysis complete: {analysis.is_redundant}")
                return analysis
                
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Invalid response format: {str(e)}")
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    time.sleep(delay)
                else:
                    raise LLMAPIError(f"Invalid response format: {str(e)}")
            
            except LLMAPIError:
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    raise
            
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                raise LLMAPIError(f"Redundancy analysis failed: {str(e)}")
        
        raise LLMAPIError("Max retries exceeded")
