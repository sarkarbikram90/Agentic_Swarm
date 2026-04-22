# The Nervous System of the Swarm, handling communication and shared memory

import asyncio
from typing import Callable, Dict, List

class MessageBus:
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.message_log = []  # Shared memory of truth

    def subscribe(self, topic: str, callback: Callable):
        if topic not in self.subscribers:
            self.subscribers[topic] = []
        self.subscribers[topic].append(callback)

    async def publish(self, topic: str, message: dict, sender_id: str):
        message['sender'] = sender_id
        message['timestamp'] = asyncio.get_event_loop().time()
        self.message_log.append(message)
        
        # Broadcast to all listeners of this topic
        if topic in self.subscribers:
            tasks = [cb(message) for cb in self.subscribers[topic]]
            await asyncio.gather(*tasks, return_exceptions=True)
            
    async def broadcast(self, message: dict, sender_id: str):
        # 'all' topic goes to everyone
        await self.publish('all', message, sender_id)