from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_path: str = "data/retroai.db"
    jira_url: str = "https://netskope.atlassian.net"
    jira_username: str = ""
    jira_api_token: str = ""
    default_board_id: str = "14955"
    default_sprint_id: str = "57582"
    cors_origins: list[str] = ["http://localhost:5173"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
