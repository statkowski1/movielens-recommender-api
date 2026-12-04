from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    database_url: str = Field(..., alias='DATABASE_URL_FASTAPI')
    model_path: str = Field(..., alias='MODEL_PATH')
    mapping_path: str = Field(..., alias='MAPPING_PATH')
    train_matrix_csr_path: str = Field(..., alias='TRAIN_MATRIX_CSR_PATH')


settings = Settings()
