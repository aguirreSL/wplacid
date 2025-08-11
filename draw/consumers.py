from channels.generic.websocket import AsyncWebsocketConsumer
import json

class DrawConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        print("[DrawConsumer] connect called")
        self.room_name = "canvas"
        self.room_group_name = "draw_" + self.room_name
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        print("[DrawConsumer] disconnect called")
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        print(f"[DrawConsumer] receive called: {text_data}")
        data = json.loads(text_data)
        # Repassa para todos no grupo
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'draw_event',
                'lat': data.get('lat'),
                'lng': data.get('lng'),
                'color': data.get('color', '#ff0000'),
            }
        )

    async def draw_event(self, event):
        print(f"[DrawConsumer] draw_event called: {event}")
        await self.send(text_data=json.dumps({
            'lat': event.get('lat'),
            'lng': event.get('lng'),
            'color': event.get('color', '#ff0000'),
        }))
