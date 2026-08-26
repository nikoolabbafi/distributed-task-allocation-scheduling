# Distributed Task Allocation and Scheduling

A multi-phase task allocation and scheduling project for distributed computing systems.

The goal is to assign computational tasks to available nodes while considering execution cost, resource limitations, deadlines, task dependencies, and dynamic changes in the system.

The project is implemented in Python and is divided into four main phases.

## Project Phases

### Phase 1 — Initial Task Allocation

The first phase assigns tasks to available compute nodes using a **Minimum Cost Maximum Flow (MCMF)** model.

A directed flow graph is created where:

- Tasks are connected to eligible compute nodes.
- Each task can be assigned to one node.
- Node capacity constraints are considered.
- Execution cost is used as the edge cost.

The goal is to assign as many tasks as possible while minimizing the total execution cost.

**Implementation:**

`phase1_task_allocation.py`

---

### Phase 2 — Time-Aware Scheduling

The second phase extends the allocation problem by introducing scheduling constraints.

It considers:

- Task deadlines
- Execution duration
- Node capacity at different time slots
- Dependencies between tasks
- Valid execution start times

Task dependencies are represented as a directed graph, and cyclic dependencies are detected before scheduling.

The scheduler searches for a feasible assignment and execution time for each task while minimizing the total execution cost.

**Implementation:**

`phase2_time_aware_scheduling.py`

---

### Phase 3 — Dynamic Reallocation

The third phase handles changes that may happen while the system is running.

Supported events include:

- Node failures
- New task arrivals
- Addition of new compute nodes
- Changes in node resource capacity

The scheduler tries to keep the existing assignments and schedules unchanged whenever possible. When a node fails, a new task arrives, or the system changes in another way, it updates only the tasks that are directly affected by that event.

The final cost may also include penalties for task reassignment or failed tasks.

**Implementation:**

`phase3_dynamic_reallocation.py`

---

### Phase 4 — Local Node Scheduling

The final phase focuses on scheduling tasks that have already been assigned to a specific compute node.

For each node, the scheduler considers:

- Task duration
- CPU requirements
- Available CPU capacity per time slot
- Task deadlines
- Deadline miss penalties

The implementation explores possible schedules and selects the solution with the lowest penalty while also reducing unnecessary idle time.

**Implementation:**

`phase4_local_scheduling.py`

---

## Summary

This project demonstrates how graph algorithms and scheduling techniques can be combined to solve task allocation problems in distributed systems.

The four phases gradually extend the problem from simple cost-based task assignment to time-aware scheduling, dynamic reallocation, and local node-level execution scheduling.