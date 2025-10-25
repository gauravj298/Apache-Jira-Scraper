import asyncio
import aiohttp
import random
import time
from typing import Optional, Dict, Any
from config import MAX_RETRY_ATTEMPTS, REQUEST_TIMEOUT

class HTTPRetryException(Exception):
    pass

def default_backoff(attempt: int, base: float=1.0, cap: float=60.0) -> float:
    """Exponential backoff with jitter."""
    exp = min(cap, base * (2 ** (attempt - 1)))
    return random.uniform(0, exp)

async def safe_get_async(session: aiohttp.ClientSession, url: str, headers: Dict[str,str], 
                        params: Dict[str,Any]=None, timeout: float=REQUEST_TIMEOUT, 
                        max_attempts: int=MAX_RETRY_ATTEMPTS) -> aiohttp.ClientResponse:
    """Async GET with retry, exponential backoff, handling 429 Retry-After and 5xx."""
    attempt = 0
    while attempt < max_attempts:
        attempt += 1
        try:
            timeout_config = aiohttp.ClientTimeout(total=timeout)
            resp = await session.get(url, headers=headers, params=params, timeout=timeout_config)
            
            if resp.status == 200:
                return resp
            
            if resp.status == 429:
                retry_after = resp.headers.get("Retry-After")
                wait = float(retry_after) if retry_after else default_backoff(attempt)
                print(f"[HTTP] 429 Too Many Requests. Waiting {wait:.1f}s (attempt {attempt})")
                resp.close()
                await asyncio.sleep(wait)
                continue
            
            if 500 <= resp.status < 600:
                wait = default_backoff(attempt)
                print(f"[HTTP] Server error {resp.status}. Backoff {wait:.1f}s (attempt {attempt})")
                resp.close()
                await asyncio.sleep(wait)
                continue
            
            # Non-retriable 4xx
            resp.close()
            resp.raise_for_status()
            
        except (aiohttp.ClientError, aiohttp.ClientConnectionError) as e:
            wait = default_backoff(attempt)
            print(f"[HTTP] Connection error {attempt}/{max_attempts}: {e}. Backoff {wait:.1f}s")
            await asyncio.sleep(wait)
            continue
        except asyncio.TimeoutError as e:
            wait = default_backoff(attempt)
            print(f"[HTTP] TimeoutError {attempt}/{max_attempts}: {e}. Backoff {wait:.1f}s")
            await asyncio.sleep(wait)
            continue
    
    raise HTTPRetryException(f"Failed GET {url} after {max_attempts} attempts")
