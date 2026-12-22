import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent/"src"))
from ai_evals_foundations.core import default_benchmark, run_benchmark, expectation_table, simulated_support_reply, score_response

print("Expectation table (user input | expected behaviour | system expectation)")
for r in expectation_table():
    print(f"- {r.user_input} | {r.expected_behaviour} | {r.system_expectation}")

bench=default_benchmark()
print(f"\nBenchmark: {bench.name}  metrics={[m.name for m in bench.metrics()]}  cases={len(bench.cases)}")
result=run_benchmark(bench)
for row in result["rows"]:
    detail=", ".join(f"{s['metric']}={s['score']}" for s in row["scores"])
    print(f"- {row['case_id']}: {'PASS' if row['passed'] else 'FAIL'}  ({detail})")
print(f"Pass rate: {result['passed']}/{result['cases']} = {result['pass_rate']}")

print("\nSame intent, different phrasing (simulated probabilistic behaviour):")
for phrasing in ["Please help me get a refund","refund now"]:
    reply=simulated_support_reply(phrasing)
    s=score_response(reply, bench.rubrics[0])
    print(f"- {phrasing!r} -> {reply!r}  helpfulness={s['score']} passed={s['passed']}")
