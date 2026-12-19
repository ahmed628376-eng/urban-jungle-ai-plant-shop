import json
import mimetypes
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from app.data import PLANTS_DB
from app.recommender import AIPlantRecommender


ROOT = Path(__file__).resolve().parents[1]
MAX_REQUEST_BYTES = 16_384
recommender = AIPlantRecommender(PLANTS_DB)


def _load_env_file() -> None:
    env_file = ROOT / ".env"
    if not env_file.is_file():
        return
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            value = value.strip().strip("\"'")
            if name.strip() and name.strip() not in os.environ:
                os.environ[name.strip()] = value
    except OSError:
        print("Could not read local .env file; environment variables remain available.", flush=True)


_load_env_file()


def _gemini_scores(need: str, pet_safe_only: bool) -> dict[str, float] | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
    plants = [p for p in PLANTS_DB if not pet_safe_only or p.pet_safe]
    candidates = [
        {"id": p.id, "name": p.name, "description": p.description,
         "light": p.light, "humidity": p.humidity, "care_level": p.care_level}
        for p in plants
    ]
    prompt = (
        "قيّم مدى ملاءمة كل نبات لاحتياج العميل. أعد JSON فقط بالشكل "
        '{"scores":[{"id":"معرف النبات","score":0}]}. '
        "أعد عنصرًا واحدًا لكل معرف من القائمة، واجعل الدرجة من 0 إلى 100. "
        "لا تخترع نباتات أو معرفات.\n"
        f"احتياج العميل: {need}\nقائمة النباتات: {json.dumps(candidates, ensure_ascii=False)}"
    )
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
    }).encode("utf-8")
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            response_data = json.loads(response.read().decode("utf-8"))
        response_text = response_data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(response_text)
        scores = parsed.get("scores")
        if not isinstance(scores, list):
            return None
        result: dict[str, float] = {}
        allowed_ids = {p.id for p in plants}
        for item in scores:
            if not isinstance(item, dict) or item.get("id") not in allowed_ids:
                continue
            value = float(item["score"])
            if not 0 <= value <= 100:
                return None
            result[item["id"]] = value
        return result if allowed_ids.issubset(result) else None
    except urllib.error.HTTPError as exc:
        print(f"Gemini returned HTTP {exc.code}; using local recommender.", flush=True)
        return None
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, TypeError, ValueError) as exc:
        print(f"Gemini unavailable; using local recommender ({type(exc).__name__}).", flush=True)
        return None


class PlantRequestHandler(BaseHTTPRequestHandler):
    def _cors_headers(self) -> dict[str, str]:
        origin = self.headers.get("Origin", "")
        parsed = urlsplit(origin)
        if parsed.scheme in {"http", "https"} and parsed.hostname in {"localhost", "127.0.0.1"}:
            return {"Access-Control-Allow-Origin": origin, "Vary": "Origin"}
        return {}

    def _send_json(self, status: int, data: dict, extra_headers: dict[str, str] | None = None) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        headers = self._cors_headers()
        headers.update(extra_headers or {})
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        request_path = unquote(urlsplit(self.path).path)
        if request_path.lower().endswith(".php"):
            self.send_error(501, "PHP must run through Apache/XAMPP.")
            return
        if request_path == "/":
            request_path = "/index.html"
        target = (ROOT / request_path.lstrip("/")).resolve()
        if target != ROOT and ROOT not in target.parents:
            self.send_error(403)
            return
        if not target.is_file():
            self.send_error(404)
            return
        body = target.read_bytes()
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        request_path = urlsplit(self.path).path
        if request_path != "/api/recommend":
            self._send_json(404, {"status": "error", "message": "المسار غير موجود."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_REQUEST_BYTES:
                self._send_json(413, {"status": "error", "message": "حجم الطلب غير صالح."})
                return
            data = json.loads(self.rfile.read(length))
            need = str(data.get("user_need_text", "")).strip()
            temp = float(data.get("current_temp"))
            humidity = str(data.get("current_humidity", ""))
            light = str(data.get("available_light", ""))
            pet_safe = data.get("pet_safe_only", False) is True
            if not need or len(need) > 1000 or not -10 <= temp <= 60:
                raise ValueError
            if humidity not in {"low", "medium", "high"} or light not in {"low", "indirect", "direct"}:
                raise ValueError
        except (ValueError, TypeError, json.JSONDecodeError):
            self._send_json(422, {"status": "error", "message": "تحقق من وصف الاحتياج والحرارة والرطوبة والإضاءة."})
            return

        try:
            gemini_scores = _gemini_scores(need, pet_safe)
            if gemini_scores is not None:
                results = recommender.recommend_with_scores(
                    temp, humidity, light, gemini_scores, pet_safe, top_k=3
                )
                engine = "gemini"
            else:
                results = recommender.recommend(
                    user_need_text=need, current_temp=temp, current_humidity=humidity,
                    available_light=light, pet_safe_only=pet_safe, top_k=3,
                )
                engine = "local"
            if not results:
                self._send_json(422, {"status": "error", "message": "لا توجد نباتات تطابق الشروط."})
                return
            self._send_json(200, {
                "status": "success", "engine": engine,
                "recommendation": results[0], "alternatives": results[1:],
            })
        except Exception:
            self.log_error("Plant recommendation failed during model inference")
            self._send_json(500, {"status": "error", "message": "تعذر تحليل الطلب بالموديل. راجع نافذة تشغيل Python."})

    def do_OPTIONS(self) -> None:
        headers = self._cors_headers()
        if not headers:
            self.send_error(403)
            return
        self.send_response(204)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}")


if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8000
    print(f"Plant recommendation API listening at http://{host}:{port}/api/recommend", flush=True)
    ThreadingHTTPServer((host, port), PlantRequestHandler).serve_forever()
