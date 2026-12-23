import csv
from pathlib import Path
from health_calculator import analyze_health
path=Path(__file__).parent/"data"/"fault_scenarios.csv"
rows=list(csv.DictReader(path.open()))
correct=0
print("Scenario benchmark (illustrative synthetic data)")
for row in rows:
    x={k:float(row[k]) for k in ["engine_temp","battery_voltage","speed","rpm","oil_pressure","engine_hours"]}
    x["mileage"]=12.0
    predicted=analyze_health(x)["risk_tier"]
    actual=row["label"]
    correct += predicted==actual
    print(f'{row["scenario"]}: expected={actual}, predicted={predicted}')
print(f"Exact tier matches: {correct}/{len(rows)} ({correct/len(rows)*100:.1f}%)")
print("Small synthetic smoke test only; not a statistically meaningful model evaluation.")
