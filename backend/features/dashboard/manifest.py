# Describes the dashboard feature to the registry
from backend.core.registry import Feature

from .router import router

feature = Feature(
    name="dashboard",
    title="Dashboard",
    icon="file",
    router=router,
    requires=[],
    enabled=True,
)