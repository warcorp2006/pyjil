from pyjil.jil_models import JILCondition, CmdJob


def test_jil_condition_repr_and_composition():
    a = JILCondition.success("jobA")
    b = JILCondition.failure("jobB")
    combo = a & b
    assert repr(a) == "s(jobA)"
    assert repr(b) == "f(jobB)"
    assert repr(combo) == "(s(jobA) & f(jobB))"


def test_cmdjob_to_jil_attributes_with_condition():
    cond = JILCondition.terminated("jobX")
    job = CmdJob(job_name="jobY", command="echo hi", machine="host1", condition=cond)
    attrs = job.to_jil_attributes()
    assert attrs["command"] == "echo hi"
    assert attrs["condition"] == str(cond)
