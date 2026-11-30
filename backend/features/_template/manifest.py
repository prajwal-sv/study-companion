from backend.core.registry import Feature

from .router import router

# The "ID card" of this feature; discover() looks for the name "feature"
feature = Feature(
    name="template",
    title="Template",
    icon="file",
    router=router,
    requires=[],
    enabled=False,
)