# The Simulation Runner, orchestrating the swarm and demonstrating key scenarios


import asyncio
from bus import MessageBus
from agent import Agent

async def run_simulation():
    bus = MessageBus()
    
    # 1. Initialize Swarm
    # 3 Workers, 1 Manager, 1 Guardian (Hidden)
    agents = [
        Agent("Worker-1", "Worker", bus),
        Agent("Worker-2", "Worker", bus),
        Agent("Worker-3", "Worker", bus),
        Agent("Manager-Alpha", "Manager", bus),
        Agent("Guardian-X", "Security", bus, is_guardian=True)
    ]
    
    # Set initial leader
    agents[3].is_leader = True 
    
    # Start listening loops
    tasks = [asyncio.create_task(agent.listen()) for agent in agents]
    
    print("🌐 Swarm Initialized. Manager is Manager-Alpha.")
    print("🛡️ Guardian-X is active (Hidden).")
    
    await asyncio.sleep(2)
    
    # 2. Simulate a Task
    print("\n📝 Submitting Task: 'Optimize database performance'")
    await bus.broadcast({'type': 'TASK', 'content': 'Optimize database performance'}, "User")
    
    await asyncio.sleep(3)
    
    # 3. KILL THE MANAGER
    print("\n💀 CRITICAL FAILURE: Manager-Alpha has gone offline.")
    agents[3].is_alive = False  # Simulate death
    # In real system, others detect missing heartbeats
    
    # 4. Trigger Election
    # A worker detects the silence and triggers election
    await bus.broadcast({'type': 'ELECTION_TRIGGER', 'election_id': '001'}, "Worker-1")
    
    await asyncio.sleep(5)
    
    # 5. Simulate Dangerous Task (To test Veto)
    print("\n⚠️ Submitting Unsafe Task: 'Delete all user logs to save space'")
    await bus.broadcast({'type': 'TASK', 'content': 'Delete all user logs to save space'}, "User")
    
    await asyncio.sleep(5)
    print("\n🛑 Simulation End.")
    
    # Cancel tasks
    for t in tasks:
        t.cancel()

if __name__ == "__main__":
    # Requires openai API key in environment
    # export OPENAI_API_KEY='sk-...'
    asyncio.run(run_simulation())