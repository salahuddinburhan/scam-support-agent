"""Start the existing tool-backed mock runtime with isolated local state."""

from pathlib import Path
import sys

from agent import MyAgent
from config import Config
from investigation import simulator_account
from service import serve
from tools import Tools

app = MyAgent(Config(Path(sys.argv[2]) / "demo-state.db"), tools_factory=Tools,
              normalise_evidence=simulator_account)
if app.model_mode != "mock" or any(row["stage"] != "shadow" for row in app.stages().values()):
    raise RuntimeError("Demo requires a fresh mock Shadow agent")
serve(app, int(sys.argv[1]), "127.0.0.1")
