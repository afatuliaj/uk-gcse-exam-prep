"""Read pending answers or apply assistant-authored marking replies. No model API calls."""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse
import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config
from services import chat_marking


def remote_request(credentials, path, payload=None):
    base = credentials["url"].rstrip("/")
    parsed = urlparse(base)
    if parsed.scheme != "https" and parsed.hostname not in ("localhost", "127.0.0.1"):
        raise ValueError("Hosted marking requires HTTPS")
    try:
        with httpx.Client(timeout=30, follow_redirects=False) as client:
            response = client.request("POST" if payload is not None else "GET", base + path, json=payload,
                                      headers={"Authorization": f"Bearer {credentials['admin_token']}"})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as error:
        raise RuntimeError(f"Hosted marking returned HTTP {error.response.status_code}. Check the connection and owner credential.") from None
    except httpx.RequestError:
        raise RuntimeError("Could not reach the hosted marking inbox.") from None


def resolve_credentials_path() -> Path:
    override = os.environ.get("SCHOOL_APP_CREDENTIALS")
    if override:
        path = Path(override)
        if not path.is_file():
            raise FileNotFoundError(f"SCHOOL_APP_CREDENTIALS file not found: {path}")
        return path
    for parent in config.ROOT_DIR.parents:
        candidate = parent / ".secrets" / "credentials" / "school-app.json"
        if candidate.is_file():
            return candidate
    return config.ROOT_DIR.parents[2] / ".secrets" / "credentials" / "school-app.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="Use only the local file inbox")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("pending", help="Print all unanswered requests with their rubric and student answer")
    apply = sub.add_parser("apply", help="Validate and save a JSON list of assistant-authored replies")
    apply.add_argument("file", type=Path)
    args = parser.parse_args()
    if args.local:
        credentials = {}
    else:
        credential_path = resolve_credentials_path()
        if not credential_path.is_file():
            raise FileNotFoundError(
                f"Hosted credentials file not found at {credential_path}. "
                "Set SCHOOL_APP_CREDENTIALS or pass --local explicitly to read the local inbox."
            )
        credentials = json.loads(credential_path.read_text(encoding="utf-8-sig"))
        if not credentials.get("url"):
            raise ValueError(
                f"Hosted credentials file {credential_path} has no 'url'. "
                "Pass --local explicitly to read the local inbox."
            )
    if credentials.get("url"):
        if args.command == "pending":
            print(json.dumps(remote_request(credentials, "/api/admin/marking/pending")["requests"], ensure_ascii=True, indent=2))
            return
        rows = json.loads(args.file.read_text(encoding="utf-8-sig"))
        if not isinstance(rows, list):
            raise ValueError("Expected a list of marking replies")
        jobs = {job["request_id"]: job for job in remote_request(credentials, "/api/admin/marking/pending")["requests"]}
        checked = []
        for row in rows:
            rid = row["request_id"]
            job = jobs.get(rid)
            if job is None:
                raise ValueError("A request is no longer pending. Refresh the inbox before applying marks.")
            reply = {key: value for key, value in row.items() if key != "request_id"}
            chat_marking.format_result(job, reply)
            checked.append((rid, reply))
        for rid, reply in checked:
            result = remote_request(credentials, f"/api/admin/marking/{rid}/reply", reply)
            if result["score"] != reply["score"]:
                raise RuntimeError("The saved mark did not match the submitted mark")
        print(f"Saved and verified {len(checked)} hosted marking replies.")
        return
    if args.command == "pending":
        jobs = [chat_marking.read_job(path.stem) for path in (config.MARKING_DIR / "inbox").glob("*.json")
                if not chat_marking.path_for("replies", path.stem).exists()]
        print(json.dumps(sorted(jobs, key=lambda job: job["created_at"]), ensure_ascii=True, indent=2))
        return
    replies = json.loads(args.file.read_text(encoding="utf-8-sig"))
    if not isinstance(replies, list):
        raise ValueError("Expected a list of replies")
    checked = []
    seen = set()
    for row in replies:
        request_id = row["request_id"]
        if request_id in seen:
            raise ValueError("Duplicate request ID")
        seen.add(request_id)
        job = chat_marking.read_job(request_id)
        mark = chat_marking.Mark.model_validate({key: value for key, value in row.items() if key != "request_id"})
        if mark.score > job["question"]["marks"] or not mark.rationale.strip() or any(not text.strip() for text in mark.strengths + mark.improvements):
            raise ValueError("Mark or feedback is invalid")
        path = chat_marking.path_for("replies", request_id)
        data = mark.model_dump()
        if path.exists() and json.loads(path.read_text(encoding="utf-8")) != data:
            raise ValueError("A different mark already exists. Do not overwrite it without a requested review.")
        checked.append((path, data))
    for path, data in checked:
        chat_marking.atomic_write(path, data)
    print(f"Saved {len(checked)} marking replies. The web app will pick them up automatically.")


if __name__ == "__main__":
    main()
