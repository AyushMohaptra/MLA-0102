def smart_home_agent(percept):
    actions = []
    if percept["smoke"]:
        actions.append("Fire Alarm ON")
        actions.append("Unlock Doors")
    if percept["temp"] > 24:
        actions.append("AC ON")
    elif percept["temp"] < 18:
        actions.append("Heater ON")
    else:
        actions.append("HVAC OFF")
    if percept["motion"] and percept["light"] < 40:
        actions.append("Lights ON")
    else:
        actions.append("Lights OFF")
    if not percept["occupied"] and percept["door_open"]:
        actions.append("Lock Door & Send Alert")
    return actions
percepts = [
    {"temp": 29, "light": 20, "motion": True, "smoke": False, "occupied": True, "door_open": False},
    {"temp": 16, "light": 70, "motion": False, "smoke": False, "occupied": False, "door_open": True},
    {"temp": 22, "light": 15, "motion": True, "smoke": True, "occupied": True, "door_open": False},
]
for i, p in enumerate(percepts, 1):
    print(f"Scenario {i}: {smart_home_agent(p)}")
