import pytest
from ai_evals_foundations.core import *

def test_metric_requires_name():
    with pytest.raises(ValueError): Metric("","desc")
def test_rubric_requires_criteria():
    with pytest.raises(ValueError): Rubric(Metric("m","d"),())
def test_rubric_threshold_bounds():
    with pytest.raises(ValueError): Rubric(Metric("m","d"),("a",),pass_threshold=0)
    with pytest.raises(ValueError): Rubric(Metric("m","d"),("a",),pass_threshold=1.5)
def test_score_full_match():
    r=Rubric(Metric("helpfulness","d"),("refund","next step"))
    s=score_response("Refund help. Next step: share order number.",r)
    assert s["score"]==1.0 and s["passed"]
def test_score_partial():
    r=Rubric(Metric("helpfulness","d"),("refund","next step"))
    s=score_response("Refund help only.",r)
    assert s["score"]==0.5 and not s["passed"] and s["missed"]==["next step"]
def test_score_case_insensitive():
    r=Rubric(Metric("tone","d"),("I Can Help",))
    assert score_response("i can help you",r)["passed"]
def test_forbidden_phrase_blocks():
    r=Rubric(Metric("helpfulness","d"),("refund",),forbidden_phrases=("check the website",))
    s=score_response("refund - check the website",r)
    assert not s["passed"] and s["violations"]
def test_threshold_allows_partial():
    r=Rubric(Metric("m","d"),("a","b"),pass_threshold=0.5)
    assert score_response("a only",r)["passed"]
def test_benchmark_metrics_listed():
    assert [m.name for m in default_benchmark().metrics()]==["helpfulness","correctness","tone"]
def test_benchmark_run_counts():
    res=run_benchmark(default_benchmark())
    assert res["cases"]==3 and res["passed"]==2 and res["pass_rate"]==round(2/3,3)
def test_benchmark_duplicate_ids_rejected():
    b=Benchmark("b",default_benchmark().rubrics,[EvalCase("x","i","r"),EvalCase("x","i","r")])
    with pytest.raises(ValueError): b.validate()
def test_benchmark_empty_rejected():
    with pytest.raises(ValueError): Benchmark("b",[],[EvalCase("x","i","r")]).validate()
    with pytest.raises(ValueError): Benchmark("b",default_benchmark().rubrics,[]).validate()
def test_expectation_row_complete():
    assert all(r.is_complete() for r in expectation_table())
    assert not ExpectationRow("a","","c").is_complete()
def test_phrasing_variants_differ():
    a=simulated_support_reply("Please help me get a refund")
    b=simulated_support_reply("refund now")
    assert a!=b
    bench=default_benchmark()
    assert score_response(a,bench.rubrics[0])["passed"]
    assert not score_response(b,bench.rubrics[0])["passed"]
def test_unknown_input_asks_rephrase():
    assert "rephrase" in simulated_support_reply("blorp zingle")
def test_order_tracking_reply():
    assert "tracking" in simulated_support_reply("Where is my order?")
