from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # 将 '123456' 替换为 PyCharm 中显示的正确密码
    DATABASE_URL: str = "postgresql+asyncpg://postgres:123456@localhost:5432/modus_db"
    DEBUG: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# 调试打印（注意：不要在生产环境打印密码）
print(f"🔍 实际使用的数据库连接: {settings.DATABASE_URL.replace('://postgres:', '://postgres:***@')}")