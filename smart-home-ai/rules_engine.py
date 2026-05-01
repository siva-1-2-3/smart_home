# rules_engine.py
# Pure-Python expert rule engine replacing CLIPS
# Returns a list of action dicts

def evaluate_rules(room, occupancy, temperature, light, time_period):
    """
    room: string
    occupancy: "occupied" / "empty"
    temperature: "low" / "normal" / "high"
    light: "bright" / "dark"
    time_period: "morning" / "day" / "evening" / "night"
    returns: [ {room, appliance, priority, state}, ... ]
    """
    actions = []

    # ---------- Critical rules ----------
    # Emergency: room empty & high temp -> turn AC off (safety / conserve)
    if occupancy == "empty" and temperature == "high":
        actions.append({"room": room, "appliance": "ac", "priority": "critical", "state": "off"})

    # Auto shutdown in empty rooms
    if occupancy == "empty":
        actions.append({"room": room, "appliance": "all", "priority": "critical", "state": "off"})

    # ---------- Moderate rules ----------
    # Fan
    if occupancy == "occupied" and temperature == "high":
        actions.append({"room": room, "appliance": "fan", "priority": "moderate", "state": "on"})
    if temperature == "low":
        actions.append({"room": room, "appliance": "fan", "priority": "moderate", "state": "off"})

    # Lights
    if time_period == "morning":
        actions.append({"room": room, "appliance": "light", "priority": "moderate", "state": "off"})
    if light == "dark" and occupancy == "occupied":
        actions.append({"room": room, "appliance": "light", "priority": "moderate", "state": "on"})

    # AC
    if occupancy == "occupied" and temperature == "high":
        actions.append({"room": room, "appliance": "ac", "priority": "moderate", "state": "on"})
    if time_period == "night" and temperature == "normal":
        actions.append({"room": room, "appliance": "ac", "priority": "moderate", "state": "lowpower"})

    # ---------- Low-priority suggestions ----------
    if occupancy == "occupied" and temperature == "normal":
        actions.append({"room": room, "appliance": "suggestion", "priority": "low", "state": "Consider opening windows for ventilation."})
    if light == "bright" and occupancy == "occupied":
        actions.append({"room": room, "appliance": "suggestion", "priority": "low", "state": "Switch off lights to save energy."})
    if temperature == "high":
        actions.append({"room": room, "appliance": "suggestion", "priority": "low", "state": "Consider reducing AC usage."})

    # ---------- Fallback ----------
    if not actions:
        actions.append({"room": room, "appliance": "general", "priority": "low", "state": "off"})

    # de-duplicate by (appliance, state) keeping higher priority first
    seen = {}
    final = []
    priority_order = {"critical": 3, "moderate": 2, "low": 1}
    for a in sorted(actions, key=lambda x: -priority_order.get(x.get("priority","low"))):
        key = (a["appliance"], str(a["state"]))
        if key not in seen:
            seen[key] = True
            final.append(a)
    return final
