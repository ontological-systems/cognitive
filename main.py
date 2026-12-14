import pyactr as actr

class Condition:
    def __init__(self, buffer: str, slots: dict, test: bool = False, query: bool = False):
        self.buffer = buffer
        self.slots = slots
        self.test = test
        self.query = query

class Action:
    def __init__(self, buffer: str, slots: dict, modify: bool = False):
        self.buffer = buffer
        self.slots = slots
        self.modify = modify

class Rule:
    def __init__(self, name: str, lhs: [Condition], rhs: [Action]):
        self.name = name
        self.lhs = lhs
        self.rhs = rhs

    def to_dict(self):
        return {
            'name': self.name,
            'lhs': [{'buffer': cond.buffer, 'slots': cond.slots, 'test': cond.test, 'query': cond.query} for cond in self.lhs],
            'rhs': [{'buffer': action.buffer, 'slots': action.slots, 'modify': action.modify} for action in self.rhs]
        }

    def to_production_string(self):
        def compile_production(rule_dict):
            lines = []
            for clause in rule_dict["lhs"]:
                prefix = "?" + clause["buffer"] + ">" if clause.get("query") else "=" + clause["buffer"] + ">"
                lines.append(prefix)
                if "state" in clause:
                    lines.append(clause["state"])
                if "slots" in clause:
                    for k, v in clause["slots"].items():
                        lines.append(f"{k} {v}")
            lines.append("==>")
            for clause in rule_dict["rhs"]:
                prefix = "=" + clause["buffer"] + ">"
                lines.append(prefix)
                for k, v in clause["slots"].items():
                    lines.append(f"{k} {v}")
            return "\n".join(lines)
        rule_dict = self.to_dict()
        return compile_production(rule_dict)


do_task = Rule(
    name="do_task",
    lhs=[
        Condition(buffer="goal", slots={"isa": "task", "status": "retrieving"}),
        Condition(buffer="retrieval", slots={"isa": "task", "status": "pending"}, query=True)
    ],
    rhs=[
        Action(buffer="goal", slots={"isa": "task", "name": "=n", "status": "doing"}),
        Action(buffer="retrieval", slots={"isa": "task", "name": "=n", "status": "pending"}, modify=True)
    ]
)

s = do_task.to_production_string()
print(s)




quit(45)

# Environment (not strictly needed here, but good practice)
env = actr.Environment()

# Create the model
model = actr.ACTRModel()

# Define chunk type for a task
model.chunktype("task", ["name", "status"])

# Add three tasks to memory
pending_tasks = {}
for name in ["email", "laundry", "dishes"]:
    chunk = actr.makechunk(typename="task", name=name, status="pending")
    model.decmem.add(chunk)
    pending_tasks[name] = chunk



# Set starting goal
goal = model.set_goal("goal")
start = actr.makechunk(typename="task", name="init", status="start")
goal.add(start)



# Add rules

# Rule 1: Retrieve the next pending task
model.productionstring(name="get_task", string="""
=goal>
isa task
status start
==>
+retrieval>
isa task
status pending
=goal>
isa task
status retrieving
""")

# Rule 2: Task successfully retrieved → mark it as doing
model.productionstring(name="do_task", string="""
=goal>
isa task
status retrieving
?retrieval>
buffer full
=retrieval>
isa task
name =n
status pending
==>
=goal>
isa task
name =n
status doing
=retrieval>
isa task
name =n
status pending
""")

# Rule 3: Task is marked as done → remove from list
model.productionstring(name="mark_done", string="""
=goal>
isa task
name =n
status doing
=retrieval>
isa task
name =n
status pending
==>
=goal>
isa task
name =n
status start
=retrieval>
isa task
name =n
status done
""")

# Rule 4: If no tasks are left, end the simulation
model.productionstring(name="no_tasks_left", string="""
=goal>
isa task
status retrieving
?retrieval>
state error
==>
=goal>
isa task
status done
""")


# Run simulation
sim = model.simulation(trace=True)



while True:
    sim.step()
    if sim.current_event.action == "RULE FIRED: no_tasks_left":
        print("✔️ All tasks completed!")
        break
    if sim.current_event.action == "RULE FIRED: mark_done":
        chunk = next(iter(goal))
        print(f"Task completed: {chunk.name}")

        # Remove the pending version
        pending_obj = next(iter(model.retrieval))  # exact object in retrieval buffer
        if pending_obj in model.decmem:
            model.decmem.pop(pending_obj)

        # Optionally store a done version for tracking
        done_chunk = actr.makechunk(typename="task", name=chunk.name, status="done")
        model.decmem.add(done_chunk)
    if sim.show_time() > 30:
        break
