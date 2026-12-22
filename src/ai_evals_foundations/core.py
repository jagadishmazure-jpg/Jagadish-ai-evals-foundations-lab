"""Deterministic, offline foundations for AI evaluation.

Fictional data only. No live model, no network, no API keys.
The point is the vocabulary made executable: an expectation table,
a metric (a dimension), a rubric (criteria for good/bad on that
dimension), and a benchmark (metrics + rubrics + test cases).
"""
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Metric:
    """One dimension we care about, e.g. correctness or helpfulness."""
    name: str
    description: str
    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("metric name must not be empty")

@dataclass(frozen=True)
class Rubric:
    """Criteria that define good vs bad for one metric.

    Each criterion is a phrase that must appear (case-insensitive)
    in a response for that criterion to count as met. This is a
    deliberately simple, deterministic stand-in for human or
    judge-based rubric scoring.
    """
    metric: Metric
    required_phrases: tuple
    forbidden_phrases: tuple = ()
    pass_threshold: float = 1.0
    def __post_init__(self):
        if not self.required_phrases:
            raise ValueError("rubric needs at least one criterion")
        if not 0 < self.pass_threshold <= 1:
            raise ValueError("pass_threshold must be in (0, 1]")

@dataclass(frozen=True)
class EvalCase:
    case_id: str
    user_input: str
    canned_response: str

@dataclass
class Benchmark:
    """A dataset: metrics, their rubrics, and test cases together."""
    name: str
    rubrics: list
    cases: list
    def metrics(self):
        return [r.metric for r in self.rubrics]
    def validate(self):
        if not self.rubrics:
            raise ValueError("benchmark needs at least one rubric")
        if not self.cases:
            raise ValueError("benchmark needs at least one case")
        ids=[c.case_id for c in self.cases]
        if len(ids)!=len(set(ids)):
            raise ValueError("duplicate case_id in benchmark")
        return True

@dataclass(frozen=True)
class ExpectationRow:
    """One row of the expectation framework.

    user input -> expected behaviour -> what we expect of the system.
    """
    user_input: str
    expected_behaviour: str
    system_expectation: str
    def is_complete(self):
        return all(s.strip() for s in (self.user_input,self.expected_behaviour,self.system_expectation))

def score_response(response, rubric):
    """Score one response against one rubric. Deterministic."""
    text=response.lower()
    met=[p for p in rubric.required_phrases if p.lower() in text]
    missed=[p for p in rubric.required_phrases if p.lower() not in text]
    violations=[p for p in rubric.forbidden_phrases if p.lower() in text]
    score=len(met)/len(rubric.required_phrases)
    passed=score>=rubric.pass_threshold and not violations
    return {"metric":rubric.metric.name,"score":round(score,3),"passed":passed,
            "met":met,"missed":missed,"violations":violations}

def run_benchmark(benchmark):
    benchmark.validate()
    rows=[]
    for case in benchmark.cases:
        scores=[score_response(case.canned_response,r) for r in benchmark.rubrics]
        rows.append({"case_id":case.case_id,"scores":scores,
                     "passed":all(s["passed"] for s in scores)})
    passed=sum(1 for r in rows if r["passed"])
    return {"benchmark":benchmark.name,"cases":len(rows),"passed":passed,
            "pass_rate":round(passed/len(rows),3) if rows else 0.0,"rows":rows}

def simulated_support_reply(user_input):
    """Simulate phrasing sensitivity of a probabilistic system.

    Same intent, different wording, different outcome. This is a
    simulation, clearly labelled: a real model is probabilistic,
    so identical meaning does not guarantee identical behaviour.
    """
    text=user_input.lower()
    if "refund" in text and "please" in text:
        return "I can help with your refund. Next step: share your order number and I will start it today."
    if "refund" in text:
        return "Refunds are handled somewhere else. Check the website."
    if "where is my order" in text:
        return "Your order is on its way. Next step: use the tracking link in your email."
    return "I am not sure. Could you rephrase that?"

def default_benchmark():
    helpfulness=Metric("helpfulness","Does the reply address the question and give clear next steps?")
    correctness=Metric("correctness","Is the factual content right for the fictional policy?")
    tone=Metric("tone","Is the reply polite and on brand?")
    rubrics=[
        Rubric(helpfulness,("refund","next step"),forbidden_phrases=("check the website",)),
        Rubric(correctness,("order number",)),
        Rubric(tone,("i can help",),forbidden_phrases=("not my problem",)),
    ]
    cases=[
        EvalCase("case-01","Please help me get a refund",
                 "I can help with your refund. Next step: share your order number and I will start it today."),
        EvalCase("case-02","refund now","Refunds are handled somewhere else. Check the website."),
        EvalCase("case-03","Please refund my order",
                 "I can help. Next step: share your order number for the refund."),
    ]
    return Benchmark("northharvest-support-v1",rubrics,cases)

def expectation_table():
    return [
        ExpectationRow("Where is my order?","Give tracking status","Answer from order data, offer tracking link"),
        ExpectationRow("I want a refund","Start refund flow","Ask for order number, state next step, stay polite"),
        ExpectationRow("Speak to a human","Escalate","Hand off with summary, do not argue"),
    ]
