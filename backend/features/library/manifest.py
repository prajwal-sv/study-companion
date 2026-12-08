# Describes this feature to the registry.
from backend.core.registry import Feature

from .router import router

feature = Feature(
    name="library",
    title="Library",
    icon="library",
    router=router,
    requires=[],
    enabled=True,
)