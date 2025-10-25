import json
import re
from typing import Dict, Any

def strip_html(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"<[^>]+>", "", text)

def first_paragraph(text: str) -> str:
    text = strip_html(text)
    parts = re.split(r"\r?\n\r?\n", text.strip())
    return parts[0].strip() if parts else text.strip()

def derive_summary(issue: Dict[str,Any]) -> str:
    desc = issue.get('fields', {}).get('description') or ""
    summary = issue.get('fields', {}).get('summary') or first_paragraph(desc)[:400]
    return summary

def derive_qna(issue: Dict[str,Any]) -> Dict[str,str]:
    return {
        "question": "What is this issue about?",
        "answer": derive_summary(issue)
    }

def to_jsonl_item(issue: Dict[str,Any]) -> Dict[str,Any]:
    f = issue.get('fields', {})
    comments = []
    raw_comments = f.get('comment', {}).get('comments', [])
    for c in raw_comments:
        comments.append({
            "author": c.get("author", {}).get("displayName"),
            "created": c.get("created"),
            "body": strip_html(c.get("body"))
        })

    return {
        "id": issue.get("key"),
        "project": f.get('project', {}).get('key') if f.get('project') else None,
        "title": f.get('summary'),
        "status": f.get('status', {}).get('name') if f.get('status') else None,
        "priority": f.get('priority', {}).get('name') if f.get('priority') else None,
        "reporter": f.get('reporter', {}).get('displayName') if f.get('reporter') else None,
        "assignee": f.get('assignee', {}).get('displayName') if f.get('assignee') else None,
        "labels": f.get('labels', []),
        "created": f.get('created'),
        "updated": f.get('updated'),
        "description": strip_html(f.get('description')),
        "comments": comments,
        "derived": {
            "summary": derive_summary(issue),
            "qna": derive_qna(issue),
            "classification": {
                "labels": f.get('labels', []),
                "has_assignee": bool(f.get('assignee'))
            }
        }
    }

def write_jsonl(items, out_path):
    with open(out_path, "a", encoding="utf-8") as fh:
        for it in items:
            json.dump(it, fh, ensure_ascii=False)
            fh.write("\n")
