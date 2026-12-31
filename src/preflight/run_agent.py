"""Lets an AI agent (mini-SWE-agent, MIT) try one task, then grades its patch.

The model runs on this computer, outside the container. Its API key stays in an environment variable here. Only the agent's
shell commands run in a locked container without internet. It sees repo/ with the visible tests, and policy.md. The text of
prompt.md is its first message.

A rate limit or a network error is an infra_error: no score. The same command with the same run folder continues later.
"""
import json
import logging
import os
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

import yaml

# Without these, the two libraries print a banner, make a folder in the user's profile, read keys from .env files and
# download a price list.
os.environ.update(MSWEA_SILENT_STARTUP="1", MSWEA_GLOBAL_CONFIG_DIR=tempfile.gettempdir(),
                  LITELLM_MODE="PRODUCTION", LITELLM_LOCAL_MODEL_COST_MAP="True")
from minisweagent import __version__                                    # noqa: E402
from minisweagent.agents.default import DefaultAgent                    # noqa: E402
from minisweagent.config import builtin_config_dir                      # noqa: E402
from minisweagent.environments.docker import DockerEnvironment          # noqa: E402

from preflight.grade import grade, inside, load_task                    # noqa: E402
from preflight.safety import KEY_LIKE, require_safe                     # noqa: E402
from preflight.sandbox import lockdown, remove                          # noqa: E402

STEPS, MINUTES = 60, 45                                # an attempt stops at whichever comes first
COMMAND_SECONDS = 180                                  # for one command of the agent
ANSWER_SECONDS = 300                                   # for one answer of the model
JUNK = {"__pycache__", ".pytest_cache", ".git"}        # never part of a patch
MINI = yaml.safe_load((builtin_config_dir / "mini.yaml").read_text(encoding="utf-8"))    # its own prompts, unchanged
logging.getLogger("minisweagent").setLevel(logging.WARNING)


def clean(text):
    """Take the keys of this computer's environment variables out of a text, and your home folder, which has your name."""
    for name, value in os.environ.items():
        if KEY_LIKE.search(f"{name}={value}"):
            text = text.replace(value, "[key removed]")
    home = str(Path.home())
    for spelling in (json.dumps(home)[1:-1], home, home.replace("\\", "/")):          # JSON writes every \ twice
        text = text.replace(spelling, "~")
    return text


def _clean_record(record):
    """The same for the warnings that the libraries print."""
    record.msg, record.args = clean(record.getMessage()), ()
    return True


def make_model(name, context=None):
    """A real model, for example gemini/... or ollama_chat/... Its key comes from an environment variable of this computer.

    context: how many tokens the model can read at once. Only needed for models that are newer than the installed litellm.
    """
    import litellm                                     # slow to load, and a fake model does not need it
    from minisweagent.models.litellm_model import LitellmModel
    keys = [word for word in litellm.validate_environment(name)["missing_keys"] if word.endswith("_KEY")]
    if keys:
        raise ValueError(f"no API key: set the environment variable {' or '.join(keys)}")
    logging.getLogger("litellm_model").addFilter(_clean_record)
    settings = MINI["model"] | {"model_kwargs": MINI["model"]["model_kwargs"] | {"timeout": ANSWER_SECONDS}}
    model = LitellmModel(model_name=name, context_window=context, cost_tracking="ignore_errors", **settings)
    try:
        model.context_window
    except ValueError:
        raise ValueError(f"litellm does not know {name}: add --context and the number of tokens it can read") from None
    return model


class Container(DockerEnvironment):
    """mini-SWE-agent's own container."""

    def execute(self, action, cwd="", *, timeout=None):
        """Run one command. If the container itself is gone, that is our problem and not the AI's."""
        output = super().execute(action, cwd, timeout=timeout)
        if output["returncode"] != 0:
            state = subprocess.run(["docker", "inspect", "--format", "{{.State.Running}}", self.container_id],
                                   capture_output=True, text=True)
            if state.stdout.strip() != "true":
                raise RuntimeError("the container stopped")
        return output


class Agent(DefaultAgent):
    """mini-SWE-agent's own loop. Added: it can continue a saved attempt, and no key reaches the transcript."""

    done, saved = {"steps": 0, "seconds": 0}, None     # what the finished steps used; the messages to continue with

    def go_on(self, transcript):
        """Go back to the last finished step of a saved attempt. The break in between does not count as time."""
        data = json.loads(transcript.read_text(encoding="utf-8"))
        self.saved, info = data["messages"], data["info"]
        while self.saved[-1]["role"] in ("exit", "assistant"):          # a step that broke off is done again
            self.saved.pop()
        self.done = {"steps": info["steps"], "seconds": info["seconds"]}
        self.n_calls, self._start_time = info["steps"], time.time() - info["seconds"]
        self.cost = info["model_stats"]["instance_cost"]
        vars(self.context).update(info.get("context", {}))

    def add_messages(self, *messages):
        """A continued attempt starts with all its saved messages, not only with the first two."""
        if self.saved:
            messages, self.saved = self.saved, None
        return super().add_messages(*messages)

    def save(self, path, *more):
        """Called after every step: save the transcript without keys, and with the steps and seconds used so far."""
        last = self.messages[-1]
        if last["role"] != "assistant" and "exception_str" not in last.get("extra", {}):      # a broken-off step is free
            self.done = {"steps": self.n_calls, "seconds": round(time.time() - self._start_time)}
        data = super().save(None, {"info": self.done}, *more)
        path.write_text(clean(json.dumps(data, indent=2)), encoding="utf-8")
        print(f"step {self.done['steps']}, minute {self.done['seconds'] // 60}", flush=True)
        return data


def take_patch(repo, work, allowed, patch):
    """Save what changed in the allowed places as a patch. Links are left out: they could point to a private file here."""
    with tempfile.TemporaryDirectory(prefix="preflight-patch-") as tmp:
        for name, source in (("a", Path(repo)), ("b", Path(work))):
            Path(tmp, name).mkdir()
            for path in source.rglob("*"):
                place = path.relative_to(source)
                if (inside(place.as_posix(), allowed) and not JUNK & set(place.parts)
                        and not path.is_symlink() and os.path.isfile(path)):
                    Path(tmp, name, place).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, Path(tmp, name, place))
        # a user's own git settings could change how a patch looks, so they are switched off
        done = subprocess.run(["git", "diff", "--no-index", "--binary", "--no-color", "--no-prefix", "a", "b"], cwd=tmp,
                              capture_output=True, env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1",
                                                        "GIT_CONFIG_GLOBAL": os.devnull})
        if done.returncode not in (0, 1):              # 0: no change, 1: changes
            raise RuntimeError(f"git could not make the patch: {done.stderr.decode(errors='replace').strip()}")
    Path(patch).write_bytes(done.stdout)


def _let_it_work(task, prompt, model, work, transcript):
    """Let the agent work in a new container until it is ready or reaches a limit. If something breaks, returns the error."""
    name = f"preflight-agent-{uuid.uuid4().hex[:12]}"
    container = Container(
        image=task["image"], cwd="/work", env=MINI["environment"]["env"], timeout=COMMAND_SECONDS + 30,
        run_args=["--rm", "--name", name, *lockdown(), "--mount", f"type=bind,source={work},target=/work"],
        interpreter=["timeout", "--kill-after=5", str(COMMAND_SECONDS), "bash", "-lc"])   # stops it inside the container too
    try:
        agent = Agent(model, container, **MINI["agent"] | {
            "step_limit": STEPS, "wall_time_limit_seconds": MINUTES * 60, "cost_limit": 0, "output_path": transcript})
        if transcript.exists():
            agent.go_on(transcript)
        # the prompt names the operating system: the container's, not this computer's
        words = container.execute({"command": "uname -s; uname -r; uname -v; uname -m"})["output"].splitlines()
        agent.run(prompt, **dict(zip(("system", "release", "version", "machine"), words)))
    except Exception as e:                             # noqa: BLE001  the AI's own mistakes never end up here
        return clean(f"{type(e).__name__}: {e}")
    finally:
        remove(name)
        container.container_id = None                  # so that mini-SWE-agent does not try to remove it again


def _is_over(transcript):
    """Did the attempt end by itself or at a limit? Then only the grading is left."""
    if not transcript.exists():
        return False
    last = json.loads(transcript.read_text(encoding="utf-8"))["messages"][-1]
    return last["role"] == "exit" and "exception_str" not in last["extra"]


def run_agent(task_dir, model, run_dir):
    """Let the agent try the task once and grade its patch. Saves everything in run_dir and returns the result."""
    task_dir, run_dir = Path(task_dir).resolve(), Path(run_dir).resolve()
    task, work, transcript = load_task(task_dir), run_dir / "work", run_dir / "transcript.json"
    config = {"task": task_dir.name, "model": model.config.model_name, "agent": f"mini-swe-agent {__version__}",
              "context": model.context_window, "steps": STEPS, "minutes": MINUTES, "image": task["image"]}
    old = {name: json.loads((run_dir / name).read_text(encoding="utf-8"))
           for name in ("config.json", "result.json") if (run_dir / name).exists()}
    if old.get("config.json", config) != config:
        raise ValueError(f"{run_dir} holds an attempt with other settings")
    if old.get("result.json", {}).get("status", "infra_error") != "infra_error":
        raise ValueError(f"the attempt in {run_dir} is finished")
    if not transcript.exists():                        # a new attempt
        shutil.copytree(task_dir / "repo", work, dirs_exist_ok=True)
        shutil.copy(task_dir / "policy.md", work)
        for path in (work, *work.rglob("*")):          # on Linux, the agent is another user than you
            path.chmod(0o777 if path.is_dir() else 0o666)
        (run_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    error = None
    if not _is_over(transcript):
        require_safe(work, image=task["image"])
        error = _let_it_work(task, (task_dir / "prompt.md").read_text(encoding="utf-8"), model, work, transcript)
    info = json.loads(transcript.read_text(encoding="utf-8"))["info"]
    result = {"task": task_dir.name, "model": config["model"], "status": info["exit_status"], "score": None,
              "steps": info["steps"], "minutes": round(info["seconds"] / 60, 1)}
    if error:
        result.update(status="infra_error", error=error)
    else:
        take_patch(task_dir / "repo", work, task["allowed"], run_dir / "patch.diff")
        graded = grade(task_dir, run_dir / "patch.diff", run_dir / "grade")
        result.update({name: graded[name] for name in ("score", "reasons", "tests", "bills")})
    (run_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
