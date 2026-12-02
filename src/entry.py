"""PROVE Commissioning — provecx.ca Worker (Python).

Static pages in /public are served by Cloudflare's asset handler. This Worker only
runs for /api/* (see run_worker_first in wrangler.jsonc) and stores customer
requests in the D1 database bound as DB.

Endpoints
  POST  /api/enquiry              public: save a customer request
  GET   /api/enquiries            admin:  list requests (Bearer ADMIN_TOKEN)
  PATCH /api/enquiries/<id>       admin:  update status / internal notes
"""
import json
import re
from urllib.parse import parse_qs, urlsplit
from datetime import datetime, timezone

from workers import Response, WorkerEntrypoint

STATUSES = ("new", "contacted", "proposal", "won", "closed")
STAGES = (
    "",
    "Concept / early design",
    "Design development",
    "Construction documents / tender",
    "Under construction",
    "Nearing handover",
)
LIMITS = {"name": 120, "company": 160, "email": 200, "phone": 40, "stage": 60,
          "building_type": 120, "location": 160, "message": 5000}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def jres(data, status=200):
    return Response(json.dumps(data), status=status, headers={
        "content-type": "application/json; charset=utf-8",
        "cache-control": "no-store",
        "x-content-type-options": "nosniff",
    })


def clean(value, limit):
    if value is None:
        return ""
    return str(value).strip()[:limit]


def to_py(obj):
    """Convert a JS proxy (D1 result) to plain Python."""
    return obj.to_py() if hasattr(obj, "to_py") else obj


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        url = request.url
        path = urlsplit(url).path or "/"
        method = request.method.upper()

        try:
            if path == "/api/enquiry" and method == "POST":
                return await self.create_enquiry(request)
            if path == "/api/enquiries" and method == "GET":
                if not self.is_admin(request):
                    return jres({"error": "Unauthorised"}, 401)
                return await self.list_enquiries(url)
            m = re.fullmatch(r"/api/enquiries/(\d+)", path)
            if m and method == "PATCH":
                if not self.is_admin(request):
                    return jres({"error": "Unauthorised"}, 401)
                return await self.update_enquiry(int(m.group(1)), request)
            if path.startswith("/api/"):
                return jres({"error": "Not found"}, 404)
        except Exception as exc:  # noqa: BLE001 — never leak internals to the client
            print(f"API error on {method} {path}: {exc}")
            return jres({"error": "Something went wrong. Please email info@provecx.ca."}, 500)

        # Anything else falls through to the static site
        return await self.env.ASSETS.fetch(request)

    # ---------- helpers ----------
    def is_admin(self, request):
        token = getattr(self.env, "ADMIN_TOKEN", None)
        auth = request.headers.get("authorization") or ""
        return bool(token) and auth == f"Bearer {token}"

    async def create_enquiry(self, request):
        try:
            data = json.loads(await request.text())
        except ValueError:
            return jres({"error": "Invalid request."}, 400)
        if not isinstance(data, dict):
            return jres({"error": "Invalid request."}, 400)

        # Honeypot: real visitors never fill this hidden field
        if clean(data.get("website"), 200):
            return jres({"ok": True})

        rec = {k: clean(data.get(k), n) for k, n in LIMITS.items()}
        errors = []
        if not rec["name"]:
            errors.append("Please enter your name.")
        if not EMAIL_RE.match(rec["email"]):
            errors.append("Please enter a valid email address.")
        if len(rec["message"]) < 10:
            errors.append("Please add a few details about the project.")
        if rec["stage"] not in STAGES:
            rec["stage"] = ""
        if errors:
            return jres({"error": " ".join(errors)}, 400)

        created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ip = request.headers.get("cf-connecting-ip") or ""
        ua = clean(request.headers.get("user-agent"), 300)

        await self.env.DB.prepare(
            "INSERT INTO enquiries (created_at, name, company, email, phone, stage, building_type, "
            "location, message, status, source_ip, user_agent) VALUES (?,?,?,?,?,?,?,?,?,'new',?,?)"
        ).bind(created, rec["name"], rec["company"], rec["email"], rec["phone"], rec["stage"],
               rec["building_type"], rec["location"], rec["message"], ip, ua).run()
        return jres({"ok": True})

    async def list_enquiries(self, url):
        status = (parse_qs(urlsplit(url).query).get("status") or [""])[0]
        if status and status in STATUSES:
            stmt = self.env.DB.prepare(
                "SELECT * FROM enquiries WHERE status = ? ORDER BY created_at DESC LIMIT 500").bind(status)
        else:
            stmt = self.env.DB.prepare("SELECT * FROM enquiries ORDER BY created_at DESC LIMIT 500")
        res = await stmt.all()
        rows = to_py(res.results) or []
        for r in rows:
            r.pop("source_ip", None)
            r.pop("user_agent", None)
        return jres({"enquiries": rows})

    async def update_enquiry(self, enquiry_id, request):
        try:
            data = json.loads(await request.text())
        except ValueError:
            return jres({"error": "Invalid request."}, 400)
        status = clean(data.get("status"), 20)
        notes = clean(data.get("notes"), 5000)
        if status not in STATUSES:
            return jres({"error": "Unknown status."}, 400)
        updated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        await self.env.DB.prepare(
            "UPDATE enquiries SET status = ?, notes = ?, updated_at = ? WHERE id = ?"
        ).bind(status, notes, updated, enquiry_id).run()
        return jres({"ok": True})
