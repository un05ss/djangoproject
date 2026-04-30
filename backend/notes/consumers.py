import json
from channels.generic.websocket import AsyncWebsocketConsumer


class NoteConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.note_id = self.scope['url_route']['kwargs']['note_id']
        self.room_group_name = f'note_{self.note_id}'

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None:
            return
        payload = json.loads(text_data)
        event_type = payload.get('type')
        if event_type == 'content.update':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'broadcast_note',
                    'payload': payload,
                },
            )

    async def broadcast_note(self, event):
        await self.send(text_data=json.dumps(event['payload']))
