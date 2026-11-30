from backend.core.registry import Feature

from .router import router

# The "ID card" of the hello feature; enabled=True means the app will load it
feature = Feature(
    name="hello",
    title="Hello",
    icon="hand",
    router=router,
    requires=[],
    enabled=True,
)