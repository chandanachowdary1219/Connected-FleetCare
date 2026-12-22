from database.db import get_connection
from datetime import datetime

def add_vehicle(user_id, data):
    with get_connection() as c:
        c.execute("""INSERT INTO vehicles(user_id,vehicle_id,registration_no,model,vehicle_type,
        fuel_type,year,odometer_km,last_service_date) VALUES(?,?,?,?,?,?,?,?,?)""",
        (user_id,data["vehicle_id"],data["registration_no"],data["model"],data["vehicle_type"],
         data["fuel_type"],data["year"],data["odometer_km"],data["last_service_date"]))

def list_vehicles(user_id):
    with get_connection() as c:
        return [dict(r) for r in c.execute("SELECT vehicle_id,registration_no,model,vehicle_type,fuel_type,year,odometer_km,last_service_date FROM vehicles WHERE user_id=? ORDER BY vehicle_id",(user_id,))]

def delete_vehicle(user_id, vehicle_id):
    with get_connection() as c:
        c.execute("DELETE FROM vehicles WHERE user_id=? AND vehicle_id=?",(user_id,vehicle_id))
        c.execute("DELETE FROM readings WHERE user_id=? AND vehicle_id=?",(user_id,vehicle_id))
        c.execute("DELETE FROM maintenance WHERE user_id=? AND vehicle_id=?",(user_id,vehicle_id))
        c.execute("DELETE FROM alerts WHERE user_id=? AND vehicle_id=?",(user_id,vehicle_id))

def save_reading(user_id, vehicle_id, values, result):
    ts=datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    with get_connection() as c:
        c.execute("""INSERT INTO readings(user_id,vehicle_id,timestamp,engine_temp,battery_voltage,speed,rpm,
        oil_pressure,mileage,engine_hours,engine_health,thermal_health,duty_health,overall_health,
        risk_tier,issues,recommendation) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (user_id,vehicle_id,ts,values["engine_temp"],values["battery_voltage"],values["speed"],values["rpm"],
         values["oil_pressure"],values["mileage"],values["engine_hours"],result["engine_health"],
         result["thermal_health"],result["duty_health"],result["overall_health"],result["risk_tier"],
         "; ".join(result["issues"]),result["recommendation"]))
        if result["risk_tier"] == "HIGH":
            c.execute("INSERT INTO alerts(user_id,vehicle_id,severity,message) VALUES(?,?,?,?)",
                      (user_id,vehicle_id,"HIGH",f'{"; ".join(result["issues"])}. {result["recommendation"]}'))
    return ts

def recent_readings(user_id, limit=100):
    with get_connection() as c:
        return [dict(r) for r in c.execute("""SELECT vehicle_id,timestamp,engine_temp,battery_voltage,
        overall_health,risk_tier,issues FROM readings WHERE user_id=? ORDER BY id DESC LIMIT ?""",(user_id,limit))]

def latest_readings(user_id):
    with get_connection() as c:
        rows=c.execute("""SELECT r.* FROM readings r JOIN
        (SELECT vehicle_id,MAX(id) mid FROM readings WHERE user_id=? GROUP BY vehicle_id) x
        ON r.id=x.mid WHERE r.user_id=?""",(user_id,user_id)).fetchall()
        return [dict(r) for r in rows]

def dashboard_summary(user_id):
    latest=latest_readings(user_id)
    with get_connection() as c:
        total=c.execute("SELECT COUNT(*) n FROM vehicles WHERE user_id=?",(user_id,)).fetchone()["n"]
    return {"total":total,"low":sum(x["risk_tier"]=="LOW" for x in latest),
            "medium":sum(x["risk_tier"]=="MEDIUM" for x in latest),
            "high":sum(x["risk_tier"]=="HIGH" for x in latest)}

def add_maintenance(user_id, data):
    with get_connection() as c:
        c.execute("""INSERT INTO maintenance(user_id,vehicle_id,service_date,maintenance_type,
        description,cost,next_service_date,status) VALUES(?,?,?,?,?,?,?,?)""",
        (user_id,data["vehicle_id"],data["service_date"],data["maintenance_type"],data["description"],
         data["cost"],data["next_service_date"],data["status"]))

def list_maintenance(user_id):
    with get_connection() as c:
        return [dict(r) for r in c.execute("SELECT vehicle_id,service_date,maintenance_type,description,cost,next_service_date,status FROM maintenance WHERE user_id=? ORDER BY service_date DESC",(user_id,))]

def list_alerts(user_id):
    with get_connection() as c:
        return [dict(r) for r in c.execute("SELECT id,vehicle_id,created_at,severity,message,status FROM alerts WHERE user_id=? ORDER BY id DESC",(user_id,))]

def resolve_alert(user_id, alert_id):
    with get_connection() as c:
        c.execute("UPDATE alerts SET status='Resolved' WHERE user_id=? AND id=?",(user_id,alert_id))
