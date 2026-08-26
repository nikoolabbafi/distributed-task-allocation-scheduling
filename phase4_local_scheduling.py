def phase4_node_schedule(input_data, default_miss_penalty=1):
    node = input_data["node"]
    tasks = input_data["assigned_tasks"]
    caps = [int(input_data["resource_per_time"][str(ts)]["cpu"])
            for ts in input_data["time_slots"]]
    horizon = max(input_data["time_slots"])


    tasks = sorted(tasks, key=lambda t: t["deadline"])

    best_solution = None

    def compute_idle(usage, caps, last_used):

        idle = 0
        for ts in range(last_used + 1):
            if caps[ts] > 0 and usage[ts] == 0:
                idle += 1
        return idle

    def backtrack(i, usage, schedule, penalty):
        nonlocal best_solution
        if i == len(tasks):

            last_used = -1
            for tid, st in schedule.items():
                if st is not None:
                    t = next(tt for tt in tasks if tt["id"] == tid)
                    last_used = max(last_used, st + t["duration"] - 1)
            idle = 0
            if last_used >= 0:
                idle = compute_idle(usage, caps, last_used)

            sol = {"schedule": dict(schedule), "penalty": penalty, "idle": idle}
            if (best_solution is None or
                (sol["penalty"], sol["idle"]) < (best_solution["penalty"], best_solution["idle"])):
                best_solution = sol
            return

        t = tasks[i]
        tid, dur, cpu, dl = t["id"], t["duration"], t["cpu"], t["deadline"]

        for s in range(0, dl - dur + 1):
            feasible = True
            for ts in range(s, s + dur):
                if ts > horizon or usage[ts] + cpu > caps[ts]:
                    feasible = False
                    break
            if not feasible:
                continue

            for ts in range(s, s + dur):
                usage[ts] += cpu
            schedule[tid] = s
            backtrack(i + 1, usage, schedule, penalty)

            for ts in range(s, s + dur):
                usage[ts] -= cpu
            schedule.pop(tid)


        schedule[tid] = None
        backtrack(i + 1, usage, schedule, penalty + t.get("penalty", default_miss_penalty))
        schedule.pop(tid)


    backtrack(0, [0] * (horizon + 1), {}, 0)

    execution_schedule = {}
    for t in tasks:
        tid, dur, dl = t["id"], t["duration"], t["deadline"]
        st = best_solution["schedule"].get(tid, None)
        meets = False
        if st is not None:
            meets = (st + dur - 1) <= dl
        execution_schedule[tid] = {"start_time": st, "meets_deadline": meets}

    return {
        "execution_schedule": execution_schedule,
        "total_idle_time": best_solution["idle"],
        "penalty_cost": best_solution["penalty"]
    }


if __name__ == "__main__":
    input_example = {
        "node": "N1",
        "assigned_tasks": [
            {"id": "T1", "cpu": 2, "ram": 2, "duration": 1, "deadline": 2},
            {"id": "T3", "cpu": 2, "ram": 1, "duration": 2, "deadline": 4, "penalty": 2},
            {"id": "T4", "cpu": 1, "ram": 1, "duration": 1, "deadline": 3}
        ],
        "resource_per_time": {
            "0": {"cpu": 2},
            "1": {"cpu": 2},
            "2": {"cpu": 2},
            "3": {"cpu": 2}
        },
        "time_slots": [0, 1, 2, 3]
    }

    print(phase4_node_schedule(input_example))
