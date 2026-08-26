import networkx as nx

def phase1_task_assignment(tasks, nodes, exec_cost):
    G = nx.DiGraph()

    source = "S"
    sink = "T"

    G.add_node(source)
    G.add_node(sink)


    for task in tasks:
        task_id = task["id"]
        G.add_edge(source, task_id, capacity=1, weight=0) 
        G.add_node(task_id)

    for node in nodes:
        node_id = node["id"]
        G.add_node(node_id)

        max_tasks = 0
        for task in tasks:
            if (task["cpu"] <= node["cpu_capacity"] and
                task["ram"] <= node["ram_capacity"]):
                max_tasks += 1

                cost = exec_cost[task["id"]].get(node_id, float("inf"))
                if cost != float("inf"):
                    G.add_edge(task["id"], node_id, capacity=1, weight=cost)

        G.add_edge(node_id, sink, capacity=max_tasks, weight=0)  


    flow_dict = nx.max_flow_min_cost(G, source, sink)
    cost = nx.cost_of_flow(G, flow_dict)

  
    assignments = {}
    for task in tasks:
        task_id = task["id"]
        for node_id, f in flow_dict[task_id].items():
            if f == 1:
                assignments[task_id] = node_id
                break

    return {
        "assignments": assignments,
        "total_cost": cost
    }


tasks = [
    {"id": "T1", "cpu": 2, "ram": 4, "deadline": 2},
    {"id": "T2", "cpu": 1, "ram": 2, "deadline": 3}
]

nodes = [
    {"id": "N1", "cpu_capacity": 5, "ram_capacity": 6},
    {"id": "N2", "cpu_capacity": 3, "ram_capacity": 3}
]

exec_cost = {
    "T1": {"N1": 4, "N2": 6},
    "T2": {"N1": 3, "N2": 2}
}

result = phase1_task_assignment(tasks, nodes, exec_cost)
print(result)
