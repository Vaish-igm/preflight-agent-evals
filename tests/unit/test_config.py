import json

import pytest

from preflight.config import Config, load_config


def test_defaults_valid():
    assert load_config().seed == 0


@pytest.mark.parametrize("bad", [
    {"seed": "1"}, {"seed": True}, {"timeout_s": 0}, {"timeout_s": 1000},
    {"concurrency": 0}, {"n_boot": 10}, {"harnesses": ["magic"]}, {"harnesses": []},
])
def test_invalid_values_rejected(bad):
    with pytest.raises(ValueError):
        Config(**{**Config().__dict__, **bad}).validate()


def test_unknown_key_rejected(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"seeed": 1}))           # typo must fail loudly
    with pytest.raises(ValueError):
        load_config(p)


def test_load_file(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"seed": 7, "harnesses": ["exit_code", "hardened"]}))
    cfg = load_config(p)
    assert cfg.seed == 7 and cfg.harnesses == ("exit_code", "hardened")
