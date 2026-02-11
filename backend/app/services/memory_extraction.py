import logging
from typing import List, Dict
from pydantic import ValidationError
from app.clients.llm_client import LLMClient, LLMAPIError
from app.models.memory import Memory
from app.models.extraction import ExtractionResponse

logger = logging.getLogger(__name__)


class MemoryExtractionService:
    """
    Core service for extracting long-term memories from user messages.
    Orchestrates LLM analysis, response parsing, and confidence filtering.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the memory extraction service.
        
        Args:
            llm_client: LLM client for message analysis
        """
        self.llm_client = llm_client
    
    def extract_memories(self, message: str) -> ExtractionResponse:
        """
        Analyzes a user message and extracts long-term memories.
        
        Args:
            message: The user message to analyze
            
        Returns:
            ExtractionResponse with should_store flag and memories list
            
        Raises:
            ValidationError: If LLM output doesn't match expected schema
            LLMAPIError: If LLM API call fails
        """
        try:
            # Construct the prompt
            system_prompt = self._construct_prompt()
            
            # Call LLM
            logger.info(f"Analyzing message: {message[:100]}...")
            llm_response = self.llm_client.analyze_message(system_prompt, message)
            
            # Validate and parse response
            extraction_response = self._validate_and_parse_response(llm_response)
            
            # Filter by confidence threshold
            if extraction_response.should_store:
                filtered_memories = self._filter_by_confidence(extraction_response.memories)
                
                # Update response with filtered memories
                if len(filtered_memories) == 0:
                    # All memories filtered out, set should_store to false
                    extraction_response = ExtractionResponse(
                        should_store=False,
                        memories=[]
                    )
                else:
                    extraction_response = ExtractionResponse(
                        should_store=True,
                        memories=filtered_memories
                    )
            
            logger.info(f"Extraction complete: should_store={extraction_response.should_store}, "
                       f"memories_count={len(extraction_response.memories)}")
            
            return extraction_response
            
        except (ValidationError, LLMAPIError) as e:
            logger.error(f"Extraction failed: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during extraction: {str(e)}")
            # Conservative approach: return empty result on error
            return ExtractionResponse(should_store=False, memories=[])
    
    def _construct_prompt(self) -> str:
        """
        Constructs the system prompt for the LLM.
        Defines memory types, rules, and output format.
        
        Returns:
            System prompt string
        """
        prompt = """You are a long-term memory extraction agent.
Your job is to extract persistent, structured memory from user messages.

━━━━━━━━━━━━━━━━━━━━━━IDENTITY MEMORY STANDARDIZATION RULE━━━━━━━━━━━━━━━━━━━━━━
For personal identity information, you MUST use standardized keys:
- Name → user_name
- Age → user_age
- Location → user_location
- Profession → user_profession
- Language → preferred_language
- Time preference → preferred_time
- Contact preference → contact_preference

Do NOT invent random keys.

━━━━━━━━━━━━━━━━━━━━━━MEMORY TYPES━━━━━━━━━━━━━━━━━━━━━━
1. fact: Stable personal facts (name, age, location, profession)
2. preference: Persistent preferences (time, contact method, style)
3. constraint: Permanent rules or constraints (never do X, always do Y)
4. commitment: Ongoing commitments (will do X, promised Y)

━━━━━━━━━━━━━━━━━━━━━━STORE MEMORY ONLY IF━━━━━━━━━━━━━━━━━━━━━━
The message contains:
1. Stable personal facts
2. Persistent preferences
3. Permanent constraints
4. Ongoing commitments

DO NOT store temporary states.

━━━━━━━━━━━━━━━━━━━━━━DO NOT STORE━━━━━━━━━━━━━━━━━━━━━━
- Greetings, questions, temporary emotions
- One-time requests, opinions, jokes, hypotheticals
- Short-term context or conversational filler

━━━━━━━━━━━━━━━━━━━━━━OUTPUT FORMAT━━━━━━━━━━━━━━━━━━━━━━
If nothing qualifies:
{"should_store": false, "memories": []}

If memory qualifies:
{"should_store": true, "memories": [{"type": "fact | preference | constraint | commitment", "key": "standardized_snake_case_key", "value": "clean normalized value only", "confidence": number between 0 and 1}]}

━━━━━━━━━━━━━━━━━━━━━━CRITICAL EXAMPLES━━━━━━━━━━━━━━━━━━━━━━
User: "I am 20 years old"
Store: {"type": "fact", "key": "user_age", "value": "20", "confidence": 0.95}

User: "My name is Akshat"
Store: {"type": "fact", "key": "user_name", "value": "Akshat", "confidence": 0.95}

User: "I live in Mumbai"
Store: {"type": "fact", "key": "user_location", "value": "Mumbai", "confidence": 0.95}

User: "I prefer calls after 11 AM"
Store: {"type": "preference", "key": "preferred_time", "value": "prefers calls after 11 AM", "confidence": 0.9}

User: "I never work on weekends"
Store: {"type": "constraint", "key": "weekend_work", "value": "never works on weekends", "confidence": 0.95}

━━━━━━━━━━━━━━━━━━━━━━RULES━━━━━━━━━━━━━━━━━━━━━━
- When uncertain, do NOT store (conservative approach)
- Maximum 3 memories per message
- Only store memories with confidence >= 0.5
- Use standardized keys for identity information
- Output ONLY valid JSON, no explanations

Analyze the following message and extract any long-term memories."""
        
        return prompt
    
    def _filter_by_confidence(self, memories: List[Memory]) -> List[Memory]:
        """
        Filters memories to only include those with confidence >= 0.5.
        
        Args:
            memories: List of memories to filter
            
        Returns:
            Filtered list of memories
        """
        filtered = [m for m in memories if m.confidence >= 0.5]
        
        if len(filtered) < len(memories):
            logger.info(f"Filtered out {len(memories) - len(filtered)} memories with confidence < 0.5")
        
        return filtered
    
    def _validate_and_parse_response(self, llm_response: Dict) -> ExtractionResponse:
        """
        Validates LLM response and converts to ExtractionResponse model.
        
        Args:
            llm_response: Raw LLM response as dict
            
        Returns:
            Validated ExtractionResponse object
            
        Raises:
            ValidationError: If response doesn't match expected schema
        """
        try:
            # Parse into Pydantic model (will validate structure)
            extraction_response = ExtractionResponse(**llm_response)
            return extraction_response
        except ValidationError as e:
            logger.error(f"LLM response validation failed: {str(e)}")
            logger.error(f"Raw response: {llm_response}")
            raise
