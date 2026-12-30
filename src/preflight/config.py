"""Run configuration: loaded from JSON, strictly validated, seeds explicit."""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

KNOWN_HARNESSES = ("exit_code", "stdout", "structured_naive", "hardened")


@dataclass(frozen=True)
class Config:
    seed: int = 0
    timeout_s: float = 20.0
    concurrency: int = 4
    n_boot: int = 1000
    harnesses: tuple = field(default=KNOWN_HARNESSES)

    def validate(self):
        if not isinstance(self.seed, int) or isinstance(self.seed, bool):
            raise ValueError("seed must be an integer")
        if not isinstance(self.timeout_s, (int, float)) or not 0 < self.timeout_s <= 600:
            raise ValueError("timeout_s must be in (0, 600]")
        if not isinstance(self.concurrency, int) or not 1 <= self.concurrency <= 64:
            raise ValueError("concurrency must be an integer in [1, 64]")
        if not isinstance(self.n_boot, int) or self.n_boot < 100:
            raise ValueError("n_boot must be an integer >= 100")
        unknown = set(self.harnesses) - set(KNOWN_HARNESSES)
        if unknown or not self.harnesses:
            raise ValueError(f"unknown or empty harnesses: {sorted(unknown)}")
        return self

    def to_dict(self):
        d = asdict(self)
        d["harnesses"] = list(self.harnesses)
        return d


def load_config(path=None):
    """Load a JSON config; unknown keys are an error (typos fail loudly)."""
    if path is None:
        return Config().validate()
    raw = json.loads(Path(path).read_text())
    allowed = set(Config.__dataclass_fields__)
    extra = set(raw) - allowed
    if extra:
        raise ValueError(f"unknown config keys: {sorted(extra)}")
    if "harnesses" in raw:
        raw["harnesses"] = tuple(raw["harnesses"])
    return Config(**raw).validate()
