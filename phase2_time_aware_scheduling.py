import networkx as nx
from copy import deepcopy

INF = 10**9

def phase2_allocation_and_scheduling(tasks, nodes, exec_cost,
                                     time_slots, node_capacity_per_time,
                                     dependencies, task_duration):

    task_map = {t["id"]: t for t in tasks}
    node_ids = [n["id"] for n in nodes]
    max_slot = max(time_slots)


    base_caps = {nid: [int(node_capacity_per_time[nid][str(ts)]) for ts in range(max_slot+1)]
                 for nid in node_ids}


    dep_graph = nx.DiGraph()
    for t in tasks:
        dep_graph.add_node(t["id"])
    for dep in dependencies:
        dep_graph.add_edge(dep["before"], dep["after"])

 
    if not nx.is_directed_acyclic_graph(dep_graph):
        return {"valid": False, "reason": "Cyclic dependencies detected"}


    preds = {tid: set(dep_graph.predecessors(tid)) for tid in dep_graph.nodes}
    succs = {tid: set(dep_graph.successors(tid)) for tid in dep_graph.nodes}


    min_cost_per_task = {}
    for tid in task_map:
        cm = INF
        for nid in node_ids:
            cm = min(cm, exec_cost.get(tid, {}).get(nid, INF))
        min_cost_per_task[tid] = cm

    best = {"cost": INF, "schedule": None}

    scheduled = set()
    finish_times = {}
    schedule = {}


    ready_initial = {tid for tid in task_map if not preds[tid]}

    def earliest_start(tid):
        if not preds[tid]:
            return 0
        return max(finish_times[p] for p in preds[tid])

    def lower_bound_cost():
        return sum(min_cost_per_task[tid] for tid in task_map if tid not in scheduled)

    def search(ready_set, cost_so_far, caps):
   
        if cost_so_far + lower_bound_cost() >= best["cost"]:
            return

    
        if len(scheduled) == len(task_map):
            if cost_so_far < best["cost"]:
                best["cost"] = cost_so_far
                best["schedule"] = deepcopy(schedule)
            return

    
        ready_list = sorted(ready_set, key=lambda t: task_map[t]["deadline"])

        for tid in ready_list:
            dur = task_duration[tid]
            cpu_req = task_map[tid]["cpu"]
            dl = task_map[tid]["deadline"]
            est = earliest_start(tid)

            for nid in node_ids:
                c = exec_cost.get(tid, {}).get(nid, INF)
                if c >= INF:
                    continue

                for start in range(est, max_slot - dur + 2):
                    if start + dur - 1 > dl:
                        continue
   
                    if all(caps[nid][ts] >= cpu_req for ts in range(start, start+dur)):
  
                        for ts in range(start, start+dur):
                            caps[nid][ts] -= cpu_req
                        scheduled.add(tid)
                        schedule[tid] = {"node": nid, "start_time": start}
                        finish_times[tid] = start + dur

                        new_ready = set(ready_set)
                        new_ready.remove(tid)
                        for s in succs[tid]:
                            if all(p in scheduled for p in preds[s]):
                                new_ready.add(s)

                        search(new_ready, cost_so_far + c, caps)

   
                        scheduled.remove(tid)
                        del schedule[tid]
                        del finish_times[tid]
                        for ts in range(start, start+dur):
                            caps[nid][ts] += cpu_req
        return

    search(ready_initial, 0, deepcopy(base_caps))

    if best["schedule"] is None:
        return {"valid": False, "reason": "No feasible schedule"}
    else:
        return {"valid": True, "total_cost": best["cost"], "schedule": best["schedule"]}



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
    "T1": {"N1": 4, "N2": 2},
    "T2": {"N1": 3, "N2": 4},
    "T3": {"N1": 2, "N2": 3}
}

time_slots = [0, 1, 2, 3]
node_capacity_per_time = {
    "N1": {"0": "2", "1": "2", "2": "2", "3": "2"},
    "N2": {"0": "3", "1": "3", "2": "2", "3": "2"}
}

dependencies = [
    {"before": "T1", "after": "T3"},
    {"before": "T2", "after": "T3"}
]

task_duration = {"T1": 1, "T2": 1, "T3": 2}


result = phase2_allocation_and_scheduling(tasks, nodes, exec_cost,
                                          time_slots, node_capacity_per_time,
                                          dependencies, task_duration)
print(result)
