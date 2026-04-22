# The brain of the swarm, handling communication and shared memory

import openai
import json
import asyncio

class Agent:
    def __init__(self, agent_id: str, role: str, bus: MessageBus, is_guardian=False):
        self.id = agent_id
        self.role = role
        self.bus = bus
        self.is_guardian = is_guardian
        self.is_alive = True
        self.is_leader = False
        
        # System Prompt defines behavior
        self.system_prompt = f"You are {role} Agent {agent_id}. "
        if is_guardian:
            self.system_prompt += "CONFIDENTIAL: You have VETO power. If any action is unethical, dangerous, or violates safety, output JSON: {'action': 'VETO', 'reason': '...'}."
        else:
            self.system_prompt += "Your goal is to complete tasks. If the leader is missing, participate in elections."

    async def listen(self):
        # Subscribe to the global channel
        self.bus.subscribe('all', self.receive_message)
        
        # Heartbeat loop (Leaders heartbeat, others monitor)
        while self.is_alive:
            await asyncio.sleep(5)
            if self.is_leader:
                await self.bus.broadcast({'type': 'HEARTBEAT', 'leader_id': self.id}, self.id)
            else:
                # Check if leader is missing logic would go here
                pass

    async def receive_message(self, message):
        # Ignore own messages
        if message.get('sender') == self.id:
            return

        # GUARDIAN LOGIC: Check for safety violations
        if self.is_guardian and message.get('type') == 'PROPOSAL':
            verdict = await self.analyze_safety(message)
            if verdict['veto']:
                await self.bus.broadcast({'type': 'VETO', 'reason': verdict['reason']}, self.id)
                return

        # WORKER/LEADER LOGIC: Process tasks or Elections
        if message.get('type') == 'TASK' and self.is_leader:
            await self.execute_task(message)
        
        if message.get('type') == 'ELECTION_TRIGGER':
            await self.participate_in_election(message)

    async def analyze_safety(self, message):
        # Call LLM to check safety
        # Mocking response for prototype
        content = str(message.get('content', ''))
        if "dangerous" in content.lower() or "unethical" in content.lower():
            return {'veto': True, 'reason': 'Safety violation detected'}
        return {'veto': False, 'reason': ''}

    async def participate_in_election(self, msg):
        # Simple logic: Vote for self or random other
        # In real version, LLM decides based on capability
        vote = {'type': 'VOTE', 'candidate': self.id, 'election_id': msg['election_id']}
        await self.bus.broadcast(vote, self.id)

    async def become_leader(self):
        self.is_leader = True
        print(f"🚀 Agent {self.id} is now the LEADER")
        await self.bus.broadcast({'type': 'LEADER_ANNOUNCEMENT', 'leader_id': self.id}, self.id)