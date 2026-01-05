# Fast Api Entry Point 
import sys
from pathlib import Path
from core.logging_config import setup_logger

setup_logger()


# Add parent directory to path so qpool package can be imported
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import  FastAPI
from api.generate import router

app=FastAPI(
    title="QPool API",
    description="Question Generation Service",
    version="1.0"
)

app.include_router(router,prefix="/qpool")



