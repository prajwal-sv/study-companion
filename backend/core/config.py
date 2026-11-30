import os 
from dotenv import load_dotenv

load_dotenv()

def get_setting(name):
    value = os.getenv(name)
    if value is None:
        raise RuntimeError(f"Missing setting: {name}")
    return value