import pyactr as actr

# Environment (not strictly needed here, but good practice)
env = actr.Environment()

# Create the model
model = actr.ACTRModel()

# Define chunk type for a task
actr.chunktype("task", "name, status")

# Add three tasks to memory
task1 = actr.makechunk(typename="task", name="email", status="pending")
task2 = actr.makechunk(typename="task", name="laundry", status="pending")
task3 = actr.makechunk(typename="task", name="dishes", status="pending")

model.decmem.add(task1)
model.decmem.add(task2)
model.decmem.add(task3)



# Set starting goal
goal = model.set_goal("goal")
start = actr.makechunk(typename="task", status="start")  # no name yet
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
""")

# Rule 3: Task is marked as done → remove from list
model.productionstring(name="mark_done", string="""
=goal>
isa task
name =n
status doing
==>
=goal>
isa task
status start
""")


# Run simulation
sim = model.simulation(trace=True)



while True:
    sim.step()
    if sim.current_event.action == "RULE FIRED: mark_done":
        chunk = next(iter(goal))
        print(f"Task completed: {chunk.name}")
    if sim.show_time() > 10:
        break
