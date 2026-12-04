# Describes the chat feature to the registry
from backend.core.registry import Feature

from .router import router

feature = Feature(
    name="chat",
    title="Chat",
    icon="chat",
    router=router,
    requires=[],
    enabled=True,
)