import time
import random
import requests
from typing import Optional, Dict, Any
from config import MAX_RETRY_ATTEMPTS, REQUEST_TIMEOUT

class HTTPRetryException(Exception):
    pass

def default_backoff(attempt: int, base: float=1.0, cap: float=60.0) -> float:
    """Exponential backoff with jitter."""
    exp = min(cap, base * (2 ** (attempt - 1)))
    return random.uniform(0, exp)

def safe_get(url: str, headers: Dict[str,str], params: Dict[str,Any]=None,
             timeout: float=REQUEST_TIMEOUT, max_attempts: int=MAX_RETRY_ATTEMPTS) -> requests.Response:
    """GET with retry, exponential backoff, handling 429 Retry-After and 5xx."""
    attempt = 0
    while attempt < max_attempts:
        attempt += 1
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=timeout)
        except requests.RequestException as e:
            wait = default_backoff(attempt)
            print(f"[HTTP] RequestException {attempt}/{max_attempts}: {e}. Backoff {wait:.1f}s")
            time.sleep(wait)
            continue

        if resp.status_code == 200:
            return resp

        if resp.status_code == 429:
            retry_after = resp.headers.get("Retry-After")
            wait = float(retry_after) if retry_after else default_backoff(attempt)
            print(f"[HTTP] 429 Too Many Requests. Waiting {wait:.1f}s (attempt {attempt})")
            time.sleep(wait)
            continue

        if 500 <= resp.status_code < 600:
            wait = default_backoff(attempt)
            print(f"[HTTP] Server error {resp.status_code}. Backoff {wait:.1f}s (attempt {attempt})")
            time.sleep(wait)
            continue

        # Non-retriable 4xx
        resp.raise_for_status()

    raise HTTPRetryException(f"Failed GET {url} after {max_attempts} attempts")
