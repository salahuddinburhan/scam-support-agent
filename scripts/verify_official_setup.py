from contextlib import closing
from pathlib import Path
from sqlite3 import connect
from tempfile import TemporaryDirectory
from threading import Thread
from time import sleep
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener
import hashlib
import json

from agent import MyAgent
from budget import Budget
from config import Config
from evaluate_phase4a_simulator import call
from investigation import simulator_snapshot
from model import Language
from preflight_openai import classification_body
from privacy import assess_public_issue
from service import serve, setting
from tools import Tools

PORT = 9018

def verify():
    token = setting("SIM_TOKEN")
    assert token and not setting("PARAPHRASE_URL")
    assert setting("SIM_URL", "http://127.0.0.1:8100") == "http://127.0.0.1:8100"
    assert setting("MODEL_NAME", "gpt-6-luna") == "gpt-6-luna"
    with closing(connect(Path(".capstone_api/application.db").resolve().as_uri() + "?mode=ro", uri=True)) as db:
        projected, spent, receipt = Budget._read(db)
        assert (projected, spent) == (37475, 37475)
        assert receipt == Path(".capstone_api_receipts/application.key").read_text().strip()
    digest = {}
    for filename, expected in (
        ("prompt-v2.txt", "19d83ef8bb2a31468618cbcda327f89bb5b534118d1b874464e4c173d6744941"),
        ("dataset.jsonl", "3758d744de66619fd9fdae8332d5813c4a95fe6c0939615c3d4942ea4ef214bf"),
    ):
        digest[filename] = hashlib.sha256(Path("evaluation/phase4b2", filename).read_bytes()).hexdigest()
        assert digest[filename] == expected
    issue, _ = assess_public_issue("I think I was scammed. OTP 823456. Customer reference C12345678.", Language.EN)
    body = json.loads(classification_body(issue.render(), "Static preflight instructions", foreground=True))
    assert not body["store"] and not body["background"]
    assert not any(canary in body["input"] for canary in ("823456", "C12345678", "OTP"))
    transport = build_opener(ProxyHandler({}))

    def local(route, *, body=None, authenticated=True, expected=200):
        headers = {"Content-Type": "application/json"}
        if authenticated:
            headers["X-Sim-Token"] = token
        try:
            with transport.open(Request(f"http://127.0.0.1:{PORT}{route}", headers=headers,
                                        data=None if body is None else json.dumps(body).encode()), timeout=8) as response:
                assert response.status == expected
                return json.load(response)
        except HTTPError as error:
            if error.code != expected:
                raise

    with TemporaryDirectory(prefix="capstone-official-check-") as work:
        app = MyAgent(Config(Path(work) / "state.db"), tools_factory=Tools,
                      normalise_evidence=simulator_snapshot)
        assert app.model_mode == "mock"
        Thread(target=serve, args=(app, PORT, "127.0.0.1"), daemon=True).start()
        sleep(.4)
        checks = call("/api/check", {"url": f"http://localhost:{PORT}"})["results"]
        assert len(checks) == 6 and all(check["ok"] for check in checks)
        local("/stages", authenticated=False, expected=401)
        policy = local("/policy")
        assert policy["version"] == "1.0" and policy["rules"]["solo_confidence"] == .85
        stages = local("/stages")
        assert len(stages) == 11 and all(row["stage"] == "shadow" for row in stages.values())
        assert local("/kill_switch", body={"dry_run": True})["ok"]
        # Test the real stop only on the disposable agent after the documented dry run.
        assert local("/kill_switch", body={"dry_run": False})["ok"]
        assert all(row["stage"] == "shadow" for row in local("/stages").values())
        assert local("/audit/verify")["ok"]
    return {"setup_checks_passed": 6, "setup_checks_total": 6, "setup_mode": "mock-shadow",
            "local_simulator_auth": "missing token rejected 401", "policy_version": "1.0",
            "ordinary_a04_solo_confidence": 0.85, "shadow_actions": 11,
            "kill_switch": "documented dry run and actual stop on disposable mock agent passed",
            "agent_audit_ok": True, "privacy_projection_canaries_removed": True,
            "store": False, "background": False, "frozen_sha256": digest,
            "estimated_myr": "0.037475", "outstanding_myr": "0",
            "official_admission": "unavailable in documented student procedure",
            "official_status": "not started", "official_inference_mode": None}

if __name__ == "__main__":
    from contextlib import redirect_stdout
    import sys
    with redirect_stdout(sys.stderr):
        result = verify()
    print(json.dumps(result, indent=2))
