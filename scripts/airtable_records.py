import json
import urllib.parse
import urllib.request
from typing import Dict, Iterable, List


class AirtableClient:
    def __init__(self, pat: str, base_id: str) -> None:
        self.pat = pat
        self.base_id = base_id
        self.api_root = f"https://api.airtable.com/v0/{base_id}"

    def _request(self, method: str, path: str, payload: dict | None = None) -> dict:
        url = f"{self.api_root}/{path}"
        data = None
        headers = {
            "Authorization": f"Bearer {self.pat}",
            "Content-Type": "application/json",
        }
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")

        req = urllib.request.Request(url=url, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {}

    def list_records(self, table: str, fields: List[str] | None = None) -> List[dict]:
        records: List[dict] = []
        offset = None
        while True:
            params = {}
            if fields:
                for idx, f in enumerate(fields):
                    params[f"fields[{idx}]"] = f
            if offset:
                params["offset"] = offset
            query = urllib.parse.urlencode(params)
            path = urllib.parse.quote(table)
            if query:
                path = f"{path}?{query}"
            res = self._request("GET", path)
            records.extend(res.get("records", []))
            offset = res.get("offset")
            if not offset:
                break
        return records

    def create_records(self, table: str, fields_iter: Iterable[Dict], batch_size: int = 10) -> int:
        created = 0
        table_path = urllib.parse.quote(table)
        batch: List[dict] = []
        for f in fields_iter:
            batch.append({"fields": f})
            if len(batch) >= batch_size:
                res = self._request("POST", table_path, {"records": batch})
                created += len(res.get("records", []))
                batch = []
        if batch:
            res = self._request("POST", table_path, {"records": batch})
            created += len(res.get("records", []))
        return created
