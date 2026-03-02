from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel

# 确保从 backend 或项目根目录都能加载 .env
_backend_dir = Path(__file__).resolve().parent.parent.parent
for _env_path in (_backend_dir / ".env", _backend_dir.parent / ".env"):
    if _env_path.exists():
        load_dotenv(_env_path)
        break
else:
    load_dotenv()


def _read_optional_env(name: str) -> Optional[str]:
    value = os.getenv(name)
    if value is None:
        return None
    value = value.strip()
    return value or None


SUPPORTED_OPENAI_COMPAT_PROVIDERS: tuple[str, ...] = (
    "openai",
    "deepseek",
    "kimi",
    "zhipu",
    "bailian",
    "volcengine",
    "openrouter",
    "groq",
    "together",
    "fireworks",
)

PROVIDER_DEFAULT_BASE_URLS: dict[str, str] = {
    "openai": "https://api.openai.com/v1",
    "deepseek": "https://api.deepseek.com/v1",
    "kimi": "https://api.moonshot.cn/v1",
    "zhipu": "https://open.bigmodel.cn/api/paas/v4",
    "bailian": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "volcengine": "https://ark.cn-beijing.volces.com/api/v3",
    "openrouter": "https://openrouter.ai/api/v1",
    "groq": "https://api.groq.com/openai/v1",
    "together": "https://api.together.xyz/v1",
    "fireworks": "https://api.fireworks.ai/inference/v1",
}

PROVIDER_API_KEY_ENV: dict[str, str] = {
    "openai": "OPENAI_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
    "kimi": "MOONSHOT_API_KEY",
    "zhipu": "ZHIPU_API_KEY",
    "bailian": "DASHSCOPE_API_KEY",
    "volcengine": "ARK_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "groq": "GROQ_API_KEY",
    "together": "TOGETHER_API_KEY",
    "fireworks": "FIREWORKS_API_KEY",
}


class Settings(BaseModel):
    """Application settings loaded from environment variables."""

    APP_NAME: str = os.getenv("APP_NAME", "telecom-package-agent")
    API_V1_PREFIX: str = os.getenv("API_V1_PREFIX", "/api/v1")

    SQLALCHEMY_DATABASE_URI: str = os.getenv(
        "SQLALCHEMY_DATABASE_URI",
        "mysql+pymysql://root:password@localhost:3306/telecom_package_agent?charset=utf8mb4",
    )

    # 旧变量（保持兼容）
    OPENAI_API_KEY: Optional[str] = _read_optional_env("OPENAI_API_KEY")
    OPENAI_BASE_URL: Optional[str] = _read_optional_env("OPENAI_BASE_URL")

    # 新变量：多厂商 + 模型可配置
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai").strip().lower()
    LLM_MODEL: str = (
        _read_optional_env("LLM_MODEL")
        or _read_optional_env("OPENAI_MODEL")
        or "gpt-4o-mini"
    )
    LLM_API_KEY: Optional[str] = _read_optional_env("LLM_API_KEY")
    LLM_BASE_URL: Optional[str] = _read_optional_env("LLM_BASE_URL")

    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    def get_llm_provider(self) -> str:
        provider = (self.LLM_PROVIDER or "openai").strip().lower()
        if provider in SUPPORTED_OPENAI_COMPAT_PROVIDERS:
            return provider
        return "openai"

    def get_llm_model(self) -> str:
        return (self.LLM_MODEL or "gpt-4o-mini").strip()

    def get_llm_api_key(self) -> Optional[str]:
        if self.LLM_API_KEY:
            return self.LLM_API_KEY

        provider = self.get_llm_provider()
        provider_api_key_env = PROVIDER_API_KEY_ENV.get(provider)
        if provider_api_key_env:
            provider_api_key = _read_optional_env(provider_api_key_env)
            if provider_api_key:
                return provider_api_key

        return self.OPENAI_API_KEY

    def get_llm_base_url(self) -> str:
        if self.LLM_BASE_URL:
            return self.LLM_BASE_URL.rstrip("/")
        if self.OPENAI_BASE_URL:
            return self.OPENAI_BASE_URL.rstrip("/")

        provider = self.get_llm_provider()
        return PROVIDER_DEFAULT_BASE_URLS.get(
            provider, PROVIDER_DEFAULT_BASE_URLS["openai"]
        )

    def get_openai_client_kwargs(self) -> dict[str, str]:
        """构建 ChatOpenAI 的通用参数，统一接入 OpenAI 兼容服务。"""
        kwargs: dict[str, str] = {}
        api_key = self.get_llm_api_key()
        base_url = self.get_llm_base_url()
        if api_key:
            kwargs["openai_api_key"] = api_key
        if base_url:
            kwargs["base_url"] = base_url
        return kwargs


settings = Settings()
