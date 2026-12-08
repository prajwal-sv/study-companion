# Describes the account feature to the registry
from backend.core.registry import Feature

from .router import router

feature = Feature(
    name="account",
    title="Account",
    icon="file",
    router=router,
    requires=[],
    enabled=True,
)