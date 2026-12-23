"""A stand-in for Gemini on this machine: the real LangChain code talks to it, so the tests check what is really sent."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from PIL import Image

from damage_estimator import listing_source, vin

VIN = "1HGCM82633A004352"
TEST_VIN = "5YJSA1E56NF000000"

READING = {"notes": [{"photo": 1, "shows": "front left corner", "damage": "bumper torn off"},
                     {"photo": 2, "shows": "rear", "damage": "none visible"}],
           "airbags": {"status": "not_deployed", "which": [], "photos": [2]}, "car": "red Honda Accord",
           "looks_undamaged": ["trunk"], "not_visible": ["underbody"]}


def part(name, action="replace", confidence="seen", photos=(1,)):
    return {"part": name, "position": "front", "where": "external_visible", "damage": "broken", "reason": "photo",
            "action": action, "cause": "collision", "confidence": confidence, "photos": list(photos)}


ASSESSMENT = {"parts": [part("front bumper cover"), part("left headlight", photos=(1, 9)),
                        part("front frame rail", "repair", "possible", ())],
              "loss_type": "collision", "impact_zones": ["front left"], "photos_match_listing": "yes",
              "mismatches": [], "check_before_bidding": ["Look under the hood"], "summary": "Hit at the front left."}


GUESSES = {"parts": [{"photo": 1, "sign": "left front wheel leans inward", "part": "control arm", "position": "front left",
                      "where": "hidden", "damage": "bent", "link": "the arm holds the wheel upright"}]}
CHECKED = {"seen": [{"id": "1", "sees": "torn plastic", "verdict": "damaged"}, {"id": "2", "sees": "clean", "verdict": "no_damage"}],
           "guesses": [{"id": "P1", "sees": "the wheel leans", "verdict": "sign_holds"}]}
NORMAL = [READING, ASSESSMENT, GUESSES, CHECKED]  # the four answers of the normal way
PLAIN = {"inside": False, "look_again": False}  # the old way: only the photo reading and the list


@pytest.fixture
def gemini(monkeypatch):
    """gemini.answers: what it replies, in order. gemini.requests: what it was sent."""

    class Server(HTTPServer):
        answers, requests = [], []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.server.requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            answer = self.server.answers.pop(0)
            text = answer if isinstance(answer, str) else json.dumps(answer)
            body = json.dumps({
                "candidates": [{"content": {"role": "model", "parts": [{"text": text}]}, "finishReason": "STOP"}],
                "usageMetadata": {"promptTokenCount": 100, "candidatesTokenCount": 10, "totalTokenCount": 110}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = Server(("127.0.0.1", 0), Handler)
    server.answers, server.requests = [], []
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("GOOGLE_API_KEY", "not-a-real-key")
    monkeypatch.setenv("GOOGLE_GEMINI_BASE_URL", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setenv("AI_MODEL", "google_genai:gemini-3.8-flash")
    monkeypatch.setenv("LANGSMITH_TRACING", "false")
    yield server
    server.shutdown()


@pytest.fixture(autouse=True)
def no_outside_lookups(monkeypatch, tmp_path):
    """Tests never call the VIN decoder and never read the real test cars."""
    monkeypatch.setattr(vin, "decode", lambda v: {"Make": "HONDA", "Model": "Accord", "ModelYear": "2003"})
    index = tmp_path / "test_index.csv"
    index.write_text(f"folder,vin\nsecret_car,{TEST_VIN}\n")
    monkeypatch.setattr(listing_source, "TEST_INDEX", index)


@pytest.fixture
def make_car(tmp_path):
    def make(vin_code=VIN, photos=2, year=2003, name="my_car"):
        folder = tmp_path / name
        (folder / "photos").mkdir(parents=True)
        for n in range(1, photos + 1):
            Image.new("RGB", (64, 48), (200, 0, 0)).save(folder / "photos" / f"{n}.jpg")
        (folder / "listing.json").write_text(json.dumps({
            "identity": {"vin": vin_code, "title": f"{year} Honda Accord", "year": year},
            "auction": {"title_type": "Salvage"}, "condition": {"primary_damage": "Front end", "keys": True},
            "photos": ["https://example.com/PHOTO-LINK.jpg"],
            "not_for_ai_input": {"sale_status": "SALE-HISTORY"}, "provenance": {"source": "SOURCE-PAGE"}}))
        (folder / "report.json").write_text('{"parts": "THE-ANSWER"}')
        (folder / "transcript.txt").write_text("THE-ANSWER")
        return folder
    return make
