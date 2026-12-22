import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent/"src"))
from ai_evals_foundations.core import *

failures=[]
def check(name,cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond: failures.append(name)

bench=default_benchmark()
result=run_benchmark(bench)
check("benchmark validates and runs", result["cases"]==3)
check("good canned response passes all rubrics", result["rows"][0]["passed"])
check("weak canned response fails (reject case)", not result["rows"][1]["passed"])
# Bypass attempt: a response stuffed with forbidden phrase must not pass
bad=score_response("refund next step check the website", bench.rubrics[0])
check("forbidden phrase blocks pass even with keywords (bypass rejected)", not bad["passed"] and bad["violations"])
# Empty rubric / metric must be rejected
try:
    Rubric(Metric("x","y"),()); check("empty rubric rejected",False)
except ValueError: check("empty rubric rejected",True)
try:
    Metric("","y"); check("empty metric name rejected",False)
except ValueError: check("empty metric name rejected",True)
check("expectation rows complete", all(r.is_complete() for r in expectation_table()))
check("phrasing variants give different outcomes",
      simulated_support_reply("Please help me get a refund")!=simulated_support_reply("refund now"))
print("GATE: "+"PASS" if not failures else f"GATE: FAIL {failures}")
sys.exit(0 if not failures else 1)
