import subprocess
from types import SimpleNamespace

import pytest

from pyjil.jil_submitter import JILSubmittor, JILSubmissionError
from pyjil.jil_models import BaseJob


class DummyRenderer:
    def render_batch(self, jobs):
        # return a simple JIL string representation
        return "\n".join([f"job: {getattr(j, 'job_name', 'none')}" for j in jobs])


def test_execute_jil_success(monkeypatch):
    sub = JILSubmittor(renderer=DummyRenderer())

    # fake subprocess.run returning CompletedProcess-like object
    fake_result = SimpleNamespace(stdout="OK\n", stderr="", returncode=0)

    def fake_run(cmd, input, capture_output, check, encoding, shell):
        assert cmd[0] == "jil"
        return fake_result

    monkeypatch.setattr(subprocess, "run", fake_run)

    out, err = sub._execute_jil("some jil", ["-v", "syntax"])
    assert out == "OK"
    assert err == ""


def test_execute_jil_failure(monkeypatch):
    sub = JILSubmittor(renderer=DummyRenderer())

    def fake_run_fail(cmd, input, capture_output, check, encoding, shell):
        raise subprocess.CalledProcessError(returncode=2, cmd=cmd, output="out", stderr="err")

    monkeypatch.setattr(subprocess, "run", fake_run_fail)

    with pytest.raises(JILSubmissionError) as excinfo:
        sub._execute_jil("some jil", None)

    assert isinstance(excinfo.value, JILSubmissionError)
    assert excinfo.value.stdout == "out"
    assert excinfo.value.stderr == "err"


def test_validate_syntax_invokes_jil_with_args(monkeypatch):
    sub = JILSubmittor(renderer=DummyRenderer())

    calls = {}

    def fake_run(cmd, input, capture_output, check, encoding, shell):
        calls['cmd'] = cmd
        return SimpleNamespace(stdout="OK\n", stderr="", returncode=0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    # use a simple BaseJob instance
    job = BaseJob(job_name="j1", job_type="CMD", machine="m1")
    sub.validate_syntax(job)
    assert '-v' in calls['cmd'] and 'syntax' in calls['cmd']
