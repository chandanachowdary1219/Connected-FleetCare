import random
def generate_reading(vehicle_id, scenario="normal"):
    presets={
      "normal":(82,12.5,55,2200,38,15,250),
      "overheating":(112,12.2,45,2600,32,12,600),
      "battery":(88,11.4,40,1800,35,14,300),
      "degrading":(98,12.0,70,4200,22,11,850)
    }
    t,b,s,r,o,m,h=presets.get(scenario,presets["normal"])
    return {"vehicle_id":vehicle_id,"engine_temp":round(random.uniform(t-3,t+3),1),
            "battery_voltage":round(random.uniform(b-.2,b+.2),2),"speed":round(random.uniform(max(0,s-10),s+10),1),
            "rpm":int(random.uniform(max(500,r-300),r+300)),"oil_pressure":round(random.uniform(max(1,o-4),o+4),1),
            "mileage":round(random.uniform(max(1,m-1),m+1),1),"engine_hours":round(random.uniform(max(0,h-30),h+30),1)}
