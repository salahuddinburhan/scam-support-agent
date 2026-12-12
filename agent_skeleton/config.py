"""Local configuration for the Phase 1 core."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    state_path: Path = Path("agent_state.db")
    model_name: str = "gpt-6-luna"
