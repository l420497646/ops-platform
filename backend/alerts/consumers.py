"""
AI Ops Platform - 告警WebSocket消费者
AI Ops Platform - Alert WebSocket Consumers

功能描述 / Function Description:
- 实时告警推送 / Real-time Alert Push
- WebSocket连接管理 / WebSocket Connection Management
- 告警统计数据推送 / Alert Statistics Push
- 告警流式传输 / Alert Streaming
- 用户认证集成 / User Authentication Integration

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class AlertConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for alert updates."""

    async def connect(self):
        """Handle WebSocket connection."""
        self.alert_group_name = 'alerts'
        self.user = self.scope.get('user')

        # Check authentication
        if not self.user or not self.user.is_authenticated:
            await self.close(code=4001)
            return

        # Join alert group
        await self.channel_layer.group_add(
            self.alert_group_name,
            self.channel_name
        )

        await self.accept()
        logger.info(f"WebSocket connected: {self.channel_name}")

        # Send current stats
        await self.send_alert_stats()

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        await self.channel_layer.group_discard(
            self.alert_group_name,
            self.channel_name
        )
        logger.info(f"WebSocket disconnected: {self.channel_name}")

    async def receive(self, text_data):
        """Handle WebSocket messages from client."""
        try:
            data = json.loads(text_data)
            action = data.get('action')

            if action == 'ping':
                await self.send(text_data=json.dumps({'action': 'pong'}))
            elif action == 'get_stats':
                await self.send_alert_stats()

        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'error': 'Invalid JSON'
            }))

    async def send_alert_stats(self):
        """Send alert statistics to client."""
        stats = await self.get_alert_stats()
        await self.send(text_data=json.dumps({
            'type': 'alert_stats',
            'data': stats
        }))

    async def alert_created(self, event):
        """Handle new alert created."""
        await self.send(text_data=json.dumps({
            'type': 'alert_created',
            'data': event['data']
        }))

    async def alert_updated(self, event):
        """Handle alert updated."""
        await self.send(text_data=json.dumps({
            'type': 'alert_updated',
            'data': event['data']
        }))

    @database_sync_to_async
    def get_alert_stats(self):
        """Get alert statistics from database."""
        from alerts.models import Alert

        return {
            'total': Alert.objects.count(),
            'firing': Alert.objects.filter(status='firing').count(),
            'pending': Alert.objects.filter(status='pending').count(),
            'resolved': Alert.objects.filter(status='resolved').count(),
            'critical': Alert.objects.filter(severity='critical', status='firing').count(),
            'warning': Alert.objects.filter(severity='warning', status='firing').count(),
        }


class AlertStreamConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for streaming raw alerts."""

    async def connect(self):
        """Handle WebSocket connection."""
        self.user = self.scope.get('user')

        if not self.user or not self.user.is_authenticated:
            await self.close(code=4001)
            return

        await self.accept()
        logger.info(f"Alert stream connected: {self.channel_name}")

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        logger.info(f"Alert stream disconnected: {self.channel_name}")

    async def receive(self, text_data):
        """Handle WebSocket messages."""
        # Client can filter by source
        try:
            data = json.loads(text_data)
            if data.get('action') == 'subscribe':
                # Handle subscription to specific sources
                pass
        except json.JSONDecodeError:
            pass

    async def alert_received(self, event):
        """Forward raw alert to client."""
        await self.send(text_data=json.dumps({
            'type': 'alert_received',
            'data': event['data']
        }))
