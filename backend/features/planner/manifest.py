# Describes the planner feature to the registry
from backend.core.registry import Feature

from .router import router

feature = Feature(
    name="planner",
    title="Planner",
    icon="file",
    router=router,
    requires=[],
    enabled=True,
)