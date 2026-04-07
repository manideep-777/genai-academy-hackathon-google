"""
Rate Limiting and Retry Logic for Google Gemini API
Handles quota errors with exponential backoff and request throttling
"""
import asyncio
import time
from functools import wraps
from typing import Callable, Any
import google.generativeai as genai


class RateLimitHandler:
    """Handle rate limiting and retries for Gemini API"""
    
    def __init__(self, max_retries: int = 3, base_delay: float = 5.0, request_delay: float = 4.0):
        """
        Args:
            max_retries: Maximum number of retries on failure
            base_delay: Base delay for exponential backoff (seconds)
            request_delay: Delay between API requests to avoid rate limits (seconds)
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.request_delay = request_delay
        self._last_request_time = 0
    
    async def throttle(self):
        """
        Throttle requests to avoid rate limits.
        Ensures minimum delay between API calls.
        """
        current_time = time.time()
        time_since_last = current_time - self._last_request_time
        
        if time_since_last < self.request_delay:
            wait_time = self.request_delay - time_since_last
            print(f"⏱️  Rate limiting: waiting {wait_time:.1f}s before next API call...")
            await asyncio.sleep(wait_time)
        
        self._last_request_time = time.time()
    
    async def call_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """
        Call function with exponential backoff retry on rate limit errors.
        Also applies throttling before each call.
        
        Args:
            func: Async function to call
            *args, **kwargs: Function arguments
        
        Returns:
            Function result
        
        Raises:
            Last exception if all retries fail
        """
        last_exception = None
        
        for attempt in range(1, self.max_retries + 1):
            try:
                # Throttle before making request
                await self.throttle()
                
                # Call the function
                result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
                return result
            
            except Exception as e:
                error_msg = str(e)
                last_exception = e
                
                # Check if it's a quota/rate limit error (429)
                if "429" in error_msg or "quota" in error_msg.lower() or "rate" in error_msg.lower():
                    # Extract retry delay if provided
                    retry_delay = self._extract_retry_delay(error_msg)
                    
                    if retry_delay:
                        wait_time = retry_delay
                    else:
                        # Exponential backoff: 2s, 4s, 8s, etc.
                        wait_time = self.base_delay * (2 ** (attempt - 1))
                    
                    print(f"⚠️  Rate limit hit. Waiting {wait_time:.1f}s before retry {attempt}/{self.max_retries}...")
                    await asyncio.sleep(wait_time)
                    
                    if attempt == self.max_retries:
                        print(f"❌ All {self.max_retries} retries failed due to rate limits")
                        raise last_exception
                else:
                    # Non-rate-limit error, raise immediately
                    raise e
        
        raise last_exception
    
    def _extract_retry_delay(self, error_msg: str) -> float:
        """Extract retry delay from error message"""
        try:
            # Look for "retry in Xs" or "retry_delay { seconds: X }"
            import re
            
            # Pattern 1: "retry in 27.05s"
            match = re.search(r'retry in ([\d.]+)s', error_msg)
            if match:
                return float(match.group(1))
            
            # Pattern 2: "retry_delay { seconds: 27 }"
            match = re.search(r'retry_delay.*?seconds:\s*(\d+)', error_msg)
            if match:
                return float(match.group(1))
            
        except Exception:
            pass
        
        return None


# Global rate limit handler with conservative delays
# request_delay=4.0 means minimum 4 seconds between API calls
# This keeps us well below the 15 requests/minute limit (60s / 15 = 4s per request)
rate_limiter = RateLimitHandler(max_retries=3, base_delay=5.0, request_delay=4.0)


def with_retry(func):
    """Decorator to add retry logic to async functions"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        return await rate_limiter.call_with_retry(func, *args, **kwargs)
    return wrapper
