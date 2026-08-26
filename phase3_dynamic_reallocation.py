from copy import deepcopy

INF = 10**9

def phase3_dynamic_reallocation(
    tasks,
    nodes,
    exec_cost,
    time_slots,
    node_capacity_per_time,
    previous_schedule,
    events,
    task_duration,
    node_capacity_update=None,       
    change_penalty_per_task=1,
    failure_penalty_per_task=1
):

    task_map = {t["id"]: deepcopy(t) for t in tasks}
    node_ids = [n["id"] for n in nodes]
    max_slot = max(time_slots)


    caps = {}
    for nid, per in node_capacity_per_time.items():
        caps[nid] = [0] * (max_slot + 1)
        for ts_str, v in per.items():
            ts = int(ts_str)
            if 0 <= ts <= max_slot:
                caps[nid][ts] = int(v)

    default_node_cost = {}
    new_tasks = []


    for ev in events:
        if ev["type"] == "node_addition":
            node = ev["node"]
            nid = node["id"]
            if nid not in caps:
                caps[nid] = [0] * (max_slot + 1)
                node_ids.append(nid)
            
            for ts_str, cr in node.get("capacity_per_time", {}).items():
                ts = int(ts_str)
                if 0 <= ts <= max_slot:
                    caps[nid][ts] += int(cr.get("cpu", 0))
            default_node_cost[nid] = node.get("exec_cost", {}).get("default", None)


    if node_capacity_update:
        for nid, per in node_capacity_update.items():
            if nid not in caps:

                caps[nid] = [0] * (max_slot + 1)
                if nid not in node_ids:
                    node_ids.append(nid)
            for ts_str, delta in per.items():
                ts = int(ts_str)
                if 0 <= ts <= max_slot:
                    caps[nid][ts] += int(delta)


    failed_node_times = {}
    for ev in events:
        if ev["type"] == "node_failure":
            nid = ev["node"]
            t = int(ev["time"])
            failed_node_times.setdefault(nid, set()).add(t)

            if nid not in caps:
                caps[nid] = [0] * (max_slot + 1)
                if nid not in node_ids:
                    node_ids.append(nid)
            if 0 <= t <= max_slot:
                caps[nid][t] = 0


    for ev in events:
        if ev["type"] == "new_task":
            t = ev["task"]
            new_tasks.append(t)
            task_map[t["id"]] = deepcopy(t)
            task_duration[t["id"]] = int(t["duration"])
            if t["id"] not in exec_cost:
                exec_cost[t["id"]] = {}
            for nid, c in t.get("exec_cost", {}).items():
                exec_cost[t["id"]][nid] = int(c)

   
    failed_tasks = []
    for tid, info in previous_schedule.items():
        nid = info["node"]
        st = int(info["start_time"])
        dur = int(task_duration.get(tid, 1))
        if nid in failed_node_times:
            for ft in failed_node_times[nid]:
               
                if st <= ft < st + dur:
                    failed_tasks.append(tid)
                    break


    updated_schedule = {}
    locked = set()
    caps_work = {nid: caps[nid][:] for nid in caps}  

    affected_from_prev = [] 
    for tid, info in previous_schedule.items():
        if tid in failed_tasks:
            affected_from_prev.append(tid)  
            continue
        nid = info["node"]
        st = int(info["start_time"])
        dur = int(task_duration.get(tid, 1))
        cpu_req = int(task_map[tid]["cpu"])
        feasible = True
        if nid not in caps_work:
            feasible = False
        else:
            for ts in range(st, st + dur):
                if ts > max_slot or caps_work[nid][ts] < cpu_req:
                    feasible = False
                    break
        if feasible:
            for ts in range(st, st + dur):
                caps_work[nid][ts] -= cpu_req
            updated_schedule[tid] = {"node": nid, "start_time": st}
            locked.add(tid)
        else:
            affected_from_prev.append(tid)


    to_place = [tid for tid in affected_from_prev if tid not in locked] + [t["id"] for t in new_tasks]

    def candidate_count(tid):
        dur = int(task_duration.get(tid, 1))
        cpu_req = int(task_map[tid]["cpu"])
        cnt = 0
        for nid in node_ids:
            if nid not in caps_work:
                continue
            for st in range(0, max_slot - dur + 2):
                ok = True
                for ts in range(st, st + dur):
                    if ts > max_slot or caps_work[nid][ts] < cpu_req:
                        ok = False
                        break
                if ok:
                    cnt += 1
        return cnt

    to_place_sorted = sorted(to_place, key=lambda t: (int(task_map[t]["deadline"]), candidate_count(t)))

    reassigned_prev = []   
    newly_assigned = []   
    actually_failed = []  


    def try_assign(tid):
        prev = previous_schedule.get(tid, None)
        dur = int(task_duration.get(tid, 1))
        cpu_req = int(task_map[tid]["cpu"])
        deadline = int(task_map[tid]["deadline"])
        candidate_nodes = list(node_ids)
        if prev and prev["node"] in candidate_nodes:
            candidate_nodes.remove(prev["node"])
            candidate_nodes = [prev["node"]] + candidate_nodes

        best = None 
        for nid in candidate_nodes:
            if nid not in caps_work:
                continue
            st_from = 0
            st_to = deadline - dur
            if st_to < st_from:
                continue
            starts = list(range(st_from, st_to + 1))
            if prev and prev["node"] == nid and prev["start_time"] in starts:
                starts.remove(prev["start_time"])
                starts = [prev["start_time"]] + starts
            for st in starts:
                feasible = True
                for ts in range(st, st + dur):
                    if ts > max_slot or caps_work[nid][ts] < cpu_req:
                        feasible = False
                        break
                if not feasible:
                    continue
                if tid in exec_cost and nid in exec_cost[tid]:
                    c = exec_cost[tid][nid]
                else:
                    c = default_node_cost.get(nid, INF)
                if c >= INF:
                    continue
                changed = 0
                if not prev:
                    changed = 1
                else:
                    if prev["node"] != nid or prev["start_time"] != st:
                        changed = 1
                cand = (changed, c, st, nid)
                if best is None or cand < best:
                    best = cand
        if best is None:
            return None
        changed, c, st, nid = best
        for ts in range(st, st + dur):
            caps_work[nid][ts] -= cpu_req
        updated_schedule[tid] = {"node": nid, "start_time": st}
        if prev is None:
            newly_assigned.append(tid)
        else:
            if prev["node"] != nid or prev["start_time"] != st:
                reassigned_prev.append(tid)
            else:
                pass
        return True

    for tid in to_place_sorted:
        if tid in failed_tasks:
            actually_failed.append(tid)
            if tid in previous_schedule and tid not in reassigned_prev:
                reassigned_prev.append(tid)
            continue
        ok = try_assign(tid)
        if not ok:
            actually_failed.append(tid)
            if tid in previous_schedule and tid not in reassigned_prev:
                reassigned_prev.append(tid)


    prev_affected_ordered = [t for t in affected_from_prev] 

    final_reassigned = []
    for t in prev_affected_ordered + newly_assigned:
        if t not in final_reassigned:
            final_reassigned.append(t)


    total_exec = 0
    for tid, info in updated_schedule.items():
        nid = info["node"]
        c = exec_cost.get(tid, {}).get(nid, default_node_cost.get(nid, 0))
        total_exec += int(c)

    change_penalty = change_penalty_per_task * len(final_reassigned)
    failure_penalty = failure_penalty_per_task * len(actually_failed)
    total_cost = total_exec + change_penalty + failure_penalty

    return {
        "updated_schedule": updated_schedule,
        "reassigned_tasks": final_reassigned,
        "failed_tasks": actually_failed,
        "total_cost": total_cost,
        "change_penalty": change_penalty
    }



if __name__ == "__main__":
    tasks = [
        {"id": "T1", "cpu": 2, "ram": 4, "deadline": 3},
        {"id": "T2", "cpu": 1, "ram": 2, "deadline": 3},
        {"id": "T3", "cpu": 2, "ram": 3, "deadline": 4}
    ]
    nodes = [
        {"id": "N1", "cpu_capacity": 5, "ram_capacity": 6},
        {"id": "N2", "cpu_capacity": 6, "ram_capacity": 5}
    ]
    exec_cost = {
        "T1": {"N1": 4, "N2": 6},
        "T2": {"N1": 3, "N2": 4},
        "T3": {"N1": 2, "N2": 3}
    }
    time_slots = [0, 1, 2, 3]
    node_capacity_per_time = {
        "N1": {"0": "2", "1": "2", "2": "2", "3": "2"},
        "N2": {"0": "3", "1": "3", "2": "2", "3": "2"}
    }
    task_duration = {"T1": 1, "T2": 1, "T3": 2}

    previous_schedule = {
        "T1": {"node": "N1", "start_time": 0},
        "T2": {"node": "N2", "start_time": 1},
        "T3": {"node": "N1", "start_time": 2}
    }

    phase3_input = {
      "previous_schedule": previous_schedule,
      "events": [
        {"type": "node_failure", "node": "N2", "time": 1},
        {"type": "node_addition", "node": {
            "id": "N3",
            "capacity_per_time": {
              "0": {"cpu": 0, "ram": 0},
              "1": {"cpu": 2, "ram": 2},
              "2": {"cpu": 2, "ram": 2},
              "3": {"cpu": 2, "ram": 2}
            },
            "exec_cost": {"default": 3}
        }},
        {"type": "new_task", "task": {
            "id": "T4", "cpu": 2, "ram": 2, "deadline": 4, "duration": 1,
            "exec_cost": {"N1": 3, "N3": 2}
        }}
      ],
      "node_capacity_update": {"N1": {"2": 1}}
    }

    res = phase3_dynamic_reallocation(
        tasks=tasks,
        nodes=nodes,
        exec_cost=deepcopy(exec_cost),
        time_slots=time_slots,
        node_capacity_per_time=node_capacity_per_time,
        previous_schedule=previous_schedule,
        events=phase3_input["events"],
        task_duration=deepcopy(task_duration),
        node_capacity_update=phase3_input.get("node_capacity_update", None),
        change_penalty_per_task=1,
        failure_penalty_per_task=1
    )

    print(res)
