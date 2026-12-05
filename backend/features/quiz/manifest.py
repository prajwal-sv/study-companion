# Describes the quiz feature to the registry
# Describes the quiz feature to the registry
from backend.core.registry import Feature

from .router import router

feature = Feature(
    name="quiz",
    title="Quiz",
    icon="file",
    router=router,
    requires=[],
    enabled=True,
)