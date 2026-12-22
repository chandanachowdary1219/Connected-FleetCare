from health_calculator import analyze_health
normal={"engine_temp":80,"battery_voltage":12.6,"speed":50,"rpm":2000,"oil_pressure":40,"mileage":15,"engine_hours":100}
critical={**normal,"engine_temp":125,"battery_voltage":11.2,"oil_pressure":10}
assert analyze_health(normal)["risk_tier"]=="LOW"
assert analyze_health(critical)["risk_tier"]=="HIGH"
print("Health calculation smoke tests passed.")
