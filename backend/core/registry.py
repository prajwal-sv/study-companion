import importlib
import pkgutil
from dataclasses import dataclass, field


@dataclass
class Feature:
    name: str
    title: str
    icon: str
    router: object
    requires: list = field(default_factory=list)
    enabled: bool = True

def discover(package = "backend.features"):
    features =[]
    folder = importlib.import_module(package)
    for item in pkgutil.iter_modules(folder.__path__):
        # Skip folders starting with "_" (like _template)
        if item.name.startswith("_"):
            continue
        manifest = importlib.import_module(f"{package}.{item.name}.manifest")
        features.append(manifest.feature)
    return features
