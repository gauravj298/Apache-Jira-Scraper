import os
import json
import time
import asyncio
import aiohttp
from pathlib import Path
from typing import Dict, Any
from tqdm import tqdm
from utils import safe_get, HTTPRetryException
from async_utils import safe_get_async, HTTPRetryException as AsyncHTTPRetryException
from transformer import to_jsonl_item, write_jsonl
from config import (
    MAX_ISSUES_PER_RUN,
    PROJECT_KEYS,
    JIRA_BASE_URL,
    MAX_RESULTS_PER_REQUEST,
    API_DELAY_SECONDS,
    OUTPUT_DIR,
    CHECKPOINT_FILE,
    MAX_RETRY_ATTEMPTS,
    REQUEST_TIMEOUT,
    CLEAR_EXISTING_DATA,
    USE_ASYNC_PROCESSING,
    MAX_CONCURRENT_PROJECTS
)

# Setup
API_SEARCH = "/rest/api/2/search"
OUTPUT_DIR = Path(OUTPUT_DIR)
OUTPUT_DIR.mkdir(exist_ok=True)

USERNAME = os.environ.get("JIRA_USERNAME")
API_TOKEN = os.environ.get("JIRA_API_TOKEN")

def headers():
    return {"Accept": "application/json"}

def auth_tuple():
    if USERNAME and API_TOKEN:
        return (USERNAME, API_TOKEN)
    return None

def load_checkpoints():
    if Path(CHECKPOINT_FILE).exists():
        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {}

def save_checkpoints(cp):
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as fh:
        json.dump(cp, fh, indent=2)

def clear_existing_data():
    """Clear all existing output files and checkpoints."""
    print("🧹 CLEARING EXISTING DATA...")
    
    # Clear checkpoint file
    if Path(CHECKPOINT_FILE).exists():
        Path(CHECKPOINT_FILE).unlink()
        print(f"   ✅ Deleted {CHECKPOINT_FILE}")
    
    # Clear all output files
    if OUTPUT_DIR.exists():
        for file_path in OUTPUT_DIR.glob("*.jsonl"):
            file_path.unlink()
            print(f"   ✅ Deleted {file_path}")
    
    print("🧹 Data cleared! Starting fresh...")

def build_jql(project_key: str):
    return f"project={project_key} ORDER BY created ASC"

def fetch_all_issues_for_project(project_key: str, checkpoint: Dict[str,Any]):
    start_at = checkpoint.get(project_key, {}).get("startAt", 0)
    out_file = OUTPUT_DIR / f"{project_key}.jsonl"
    total = None
    issues_scraped_this_run = 0

    while True:
        params = {
            "jql": build_jql(project_key),
            "startAt": start_at,
            "maxResults": MAX_RESULTS_PER_REQUEST,
            "fields": "summary,description,comment,labels,assignee,reporter,priority,status,created,updated,project"
        }
        url = JIRA_BASE_URL.rstrip("/") + API_SEARCH

        try:
            resp = safe_get(url, headers=headers(), params=params)
        except HTTPRetryException as e:
            print(f"[ERROR] Exhausted retries fetching {project_key} startAt={start_at}: {e}")
            checkpoint.setdefault(project_key, {})["startAt"] = start_at
            save_checkpoints(checkpoint)
            break

        try:
            data = resp.json()
        except Exception as e:
            print(f"[ERROR] Malformed JSON response: {e}")
            time.sleep(2)
            continue

        if total is None:
            total = data.get("total", 0)
            print(f"[{project_key}] Total issues: {total}")

        issues = data.get("issues", [])
        if not issues:
            print(f"[{project_key}] No issues returned; stopping.")
            break

        items = [to_jsonl_item(issue) for issue in issues]
        write_jsonl(items, str(out_file))
        print(f"[{project_key}] Wrote {len(items)} issues (startAt={start_at})")

        issues_scraped_this_run += len(items)
        start_at += data.get("maxResults", MAX_RESULTS_PER_REQUEST)
        checkpoint.setdefault(project_key, {})["startAt"] = start_at
        save_checkpoints(checkpoint)

        # Check if we've reached the limit for this run
        if MAX_ISSUES_PER_RUN > 0 and issues_scraped_this_run >= MAX_ISSUES_PER_RUN:
            print(f"[{project_key}] Reached limit of {MAX_ISSUES_PER_RUN} issues for this run. Stopping.")
            break

        if total and start_at >= total:
            print(f"[{project_key}] Completed scraping.")
            break

        time.sleep(API_DELAY_SECONDS)

async def fetch_all_issues_for_project_async(session: aiohttp.ClientSession, project_key: str, checkpoint: Dict[str,Any]):
    """Async version of fetch_all_issues_for_project."""
    start_at = checkpoint.get(project_key, {}).get("startAt", 0)
    out_file = OUTPUT_DIR / f"{project_key}.jsonl"
    total = None
    issues_scraped_this_run = 0

    while True:
        params = {
            "jql": build_jql(project_key),
            "startAt": start_at,
            "maxResults": MAX_RESULTS_PER_REQUEST,
            "fields": "summary,description,comment,labels,assignee,reporter,priority,status,created,updated,project"
        }
        url = JIRA_BASE_URL.rstrip("/") + API_SEARCH

        try:
            resp = await safe_get_async(session, url, headers=headers(), params=params)
        except AsyncHTTPRetryException as e:
            print(f"[ERROR] Exhausted retries fetching {project_key} startAt={start_at}: {e}")
            checkpoint.setdefault(project_key, {})["startAt"] = start_at
            save_checkpoints(checkpoint)
            break

        try:
            data = await resp.json()
            resp.close()  # Close the response properly
        except Exception as e:
            print(f"[ERROR] Malformed JSON response: {e}")
            resp.close()  # Close the response even on error
            await asyncio.sleep(2)
            continue

        if total is None:
            total = data.get("total", 0)
            print(f"[{project_key}] Total issues: {total}")

        issues = data.get("issues", [])
        if not issues:
            print(f"[{project_key}] No issues returned; stopping.")
            break

        items = [to_jsonl_item(issue) for issue in issues]
        write_jsonl(items, str(out_file))
        print(f"[{project_key}] Wrote {len(items)} issues (startAt={start_at})")

        issues_scraped_this_run += len(items)
        start_at += data.get("maxResults", MAX_RESULTS_PER_REQUEST)
        checkpoint.setdefault(project_key, {})["startAt"] = start_at
        save_checkpoints(checkpoint)

        # Check if we've reached the limit for this run
        if MAX_ISSUES_PER_RUN > 0 and issues_scraped_this_run >= MAX_ISSUES_PER_RUN:
            print(f"[{project_key}] Reached limit of {MAX_ISSUES_PER_RUN} issues for this run. Stopping.")
            break

        if total and start_at >= total:
            print(f"[{project_key}] Completed scraping.")
            break

        await asyncio.sleep(API_DELAY_SECONDS)

async def scrape_projects_async(cp: Dict[str, Any]):
    """Scrape all projects concurrently."""
    print(f"🚀 ASYNC MODE: Scraping {len(PROJECT_KEYS)} projects concurrently")
    
    # Configure session with connection limits and timeouts
    connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        # Create semaphore to limit concurrent projects
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_PROJECTS)
        
        async def scrape_with_semaphore(project_key: str):
            async with semaphore:
                print(f"\n=== Scraping {project_key} (Async) ===")
                await fetch_all_issues_for_project_async(session, project_key, cp)
        
        # Create tasks for all projects
        tasks = [scrape_with_semaphore(proj.strip().upper()) for proj in PROJECT_KEYS]
        
        # Run all tasks concurrently
        await asyncio.gather(*tasks)

def main():
    # Clear existing data if configured
    if CLEAR_EXISTING_DATA:
        clear_existing_data()
    
    cp = load_checkpoints()
    
    if MAX_ISSUES_PER_RUN > 0:
        print(f"🔢 LIMIT: Scraping max {MAX_ISSUES_PER_RUN} issues per project in this run")
    else:
        print("🔢 LIMIT: No limit set - will scrape all available issues")
    
    if USE_ASYNC_PROCESSING:
        # Run async version
        asyncio.run(scrape_projects_async(cp))
    else:
        # Run sync version (original behavior)
        print("🐌 SYNC MODE: Scraping projects sequentially")
        for proj in PROJECT_KEYS:
            proj = proj.strip().upper()
            print(f"\n=== Scraping {proj} ===")
            fetch_all_issues_for_project(proj, cp)

if __name__ == "__main__":
    main()
