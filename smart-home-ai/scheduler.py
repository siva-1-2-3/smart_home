# scheduler.py
def optimize_ac_schedule(predicted_energy, comfort_hours, max_ac_hours=6):
    """
    predicted_energy: list/array of 24 predicted values
    comfort_hours: list of hours where AC is desired (e.g., [22,23,0,1])
    returns: schedule list of 24 booleans (True = AC ON)
    """
    hours = list(range(24))
    schedule = [False]*24
    for h in comfort_hours:
        schedule[h % 24] = True
    used = sum(schedule)
    remaining = max(0, max_ac_hours - used)
    candidates = [(predicted_energy[h], h) for h in hours if not schedule[h]]
    candidates.sort(key=lambda x: x[0])  # prefer low predicted energy slots
    for _, h in candidates[:remaining]:
        schedule[h] = True
    return schedule

def pretty_schedule(schedule):
    return [i for i, on in enumerate(schedule) if on]
