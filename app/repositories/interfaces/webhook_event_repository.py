from abc import ABC, abstractmethod

from app.models.webhook_event import WebhookEvent


class WebhookEventRepository(ABC):
    @abstractmethod
    def exists(self, *, event_id: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def create(self, *, webhook_event: WebhookEvent) -> WebhookEvent:
        raise NotImplementedError
