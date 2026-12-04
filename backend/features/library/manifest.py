# Describes this feature to the registry (same shape as the hello feature).
# Same import line as the hello feature (the path starts at "backend").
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