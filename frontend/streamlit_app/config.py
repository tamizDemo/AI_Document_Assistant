from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings


class UISettings(BaseSettings):
    backend_url: str = Field(default="http://localhost:8000", alias="STREAMLIT_BACKEND_URL")

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache(maxsize=1)
def get_settings() -> UISettings:
    return UISettings()
