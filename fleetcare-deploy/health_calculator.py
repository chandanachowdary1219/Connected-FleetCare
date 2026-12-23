def analyze_health(x):
    """Transparent prototype rules; not a certified mechanical diagnosis."""
    temp=x["engine_temp"]; battery=x["battery_voltage"]; oil=x["oil_pressure"]
    rpm=x["rpm"]; speed=x["speed"]; hours=x["engine_hours"]
    thermal=max(0,min(100,100-max(0,temp-85)*2.2))
    engine=100
    if oil < 20: engine-=35
    elif oil < 30: engine-=15
    if battery < 11.8: engine-=25
    elif battery < 12.2: engine-=12
    if rpm > 4500: engine-=10
    engine=max(0,min(100,engine))
    duty=max(0,min(100,100-max(0,hours-400)*0.04-max(0,speed-110)*0.2))
    overall=round(engine*.45+thermal*.35+duty*.20,1)
    issues=[]
    if temp >= 105: issues.append("Critical engine temperature")
    elif temp >= 95: issues.append("Elevated engine temperature")
    if battery < 11.8: issues.append("Low battery voltage")
    if oil < 20: issues.append("Low oil pressure")
    if rpm > 4500: issues.append("High engine RPM")
    # Safety-oriented prototype overrides for clearly abnormal readings.
    if temp >= 105 or oil < 15 or overall < 60:
        risk="HIGH"
    elif overall < 80 or temp >= 95 or battery < 12.2 or oil < 30:
        risk="MEDIUM"
    else:
        risk="LOW"
    if risk=="HIGH": recommendation="Arrange an inspection promptly; avoid operating if warning indicators are present."
    elif risk=="MEDIUM": recommendation="Schedule an inspection and monitor the next readings."
    else: recommendation="No immediate rule-based warning. Continue routine monitoring."
    if not issues: issues=["No threshold-based issue detected"]
    return {"engine_health":round(engine,1),"thermal_health":round(thermal,1),
            "duty_health":round(duty,1),"overall_health":overall,"risk_tier":risk,
            "issues":issues,"recommendation":recommendation}
