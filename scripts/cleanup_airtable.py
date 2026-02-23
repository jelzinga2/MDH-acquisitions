import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

API_ROOT = "https://api.airtable.com/v0/meta"


def _require_env(name: str) -> str:
    v = os.getenv(name, "").strip()
    if not v:
        raise RuntimeError(f"Missing required env var: {name}")
    return v


def _sanitize_workspace_id(raw: str) -> str:
    cleaned = raw.strip().rstrip("?/&")
    m = re.search(r"(wsp[a-zA-Z0-9]+)", cleaned)
    if m:
        return m.group(1)
    return cleaned


def _request(method: str, path: str, pat: str, payload: dict | None = None) -> dict:
    url = f"{API_ROOT}{path}"
    data = None
    headers = {
        "Authorization": f"Bearer {pat}",
        "Content-Type": "application/json",
    }
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url=url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8")
            if body:
                return json.loads(body)
            return {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Airtable API error {e.code} on {method} {path}: {body}") from e


def list_bases(pat: str) -> list[dict]:
    res = _request("GET", "/bases", pat)
    return res.get("bases", [])


def list_tables(pat: str, base_id: str) -> list[dict]:
    res = _request("GET", f"/bases/{base_id}/tables", pat)
    return res.get("tables", [])


def delete_base(pat: str, base_id: str, dry_run: bool) -> None:
    if dry_run:
        print(f"[DRY RUN] Would delete base: {base_id}")
        return
    _request("DELETE", f"/bases/{base_id}", pat)
    print(f"Deleted base: {base_id}")


def delete_table(pat: str, base_id: str, table_id: str, table_name: str, dry_run: bool) -> None:
    if dry_run:
        print(f"[DRY RUN] Would delete table: {table_name} ({table_id}) in {base_id}")
        return
    _request("DELETE", f"/bases/{base_id}/tables/{table_id}", pat)
    print(f"Deleted table: {table_name} ({table_id}) in {base_id}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean up Airtable partial bases and seed table")
    parser.add_argument("--workspace-id", default=os.getenv("AIRTABLE_WORKSPACE_ID", ""))
    parser.add_argument("--base-name", default=os.getenv("AIRTABLE_BASE_NAME", "MDH Acquisitions"))
    parser.add_argument("--keep-base-id", required=True, help="Base ID to keep (your successful base)")
    parser.add_argument("--delete-seed-table", action="store_true", help="Delete _Seed table in kept base")
    parser.add_argument("--apply", action="store_true", help="Execute deletes")
    args = parser.parse_args()

    dry_run = not args.apply
    pat = _require_env("AIRTABLE_PAT")
    workspace_id = _sanitize_workspace_id(args.workspace_id)
    if not workspace_id.startswith("wsp"):
        raise RuntimeError("workspace id must look like wsp...")

    bases = list_bases(pat)
    matching = [
        b for b in bases
        if b.get("workspaceId") == workspace_id and b.get("name") == args.base_name
    ]

    print(f"Found {len(matching)} base(s) named '{args.base_name}' in workspace {workspace_id}")
    for b in matching:
        print(f"- {b.get('id')} :: {b.get('name')}")

    for b in matching:
        bid = b.get("id")
        if bid and bid != args.keep_base_id:
            delete_base(pat, bid, dry_run=dry_run)

    if args.delete_seed_table:
        tables = list_tables(pat, args.keep_base_id)
        seed = [t for t in tables if t.get("name") == "_Seed"]
        for t in seed:
            delete_table(pat, args.keep_base_id, t["id"], t["name"], dry_run=dry_run)
        if not seed:
            print("No _Seed table found in kept base.")

    if dry_run:
        print("\nDry run complete. Re-run with --apply to execute deletes.")
    else:
        print("\nCleanup complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
