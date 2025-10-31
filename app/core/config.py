from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_default_region: str
    dynamodb_table_name: str
    localstack_endpoint: str

    jwt_secret_key: str
    jwt_algorithm: str
    jwt_access_token_expire_minutes: int
    jwt_refresh_token_expire_days: int

    class Config:
        env_file = ".env"

    @property
    def secret_key(self) -> str:
        return self.jwt_secret_key
    
    @property
    def algorithm(self) -> str:
        return self.jwt_algorithm       
    
    @property
    def jwt_access_token_expire_minutes(self) -> int:
        return self.jwt_access_token_expire_minutes

    @property
    def jwt_refresh_token_expire_days(self) -> int:
        return self.jwt_refresh_token_expire_days

settings = Settings()