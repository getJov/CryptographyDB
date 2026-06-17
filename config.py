import os

from dotenv import load_dotenv


load_dotenv()


def required_env(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


class Config:
    MYSQL_HOST = required_env("MYSQL_HOST")
    MYSQL_USER = required_env("MYSQL_USER")
    MYSQL_PASSWORD = required_env("MYSQL_PASSWORD")
    MYSQL_DB = required_env("MYSQL_DB")

    SECRET_KEY = required_env("SECRET_KEY")
    PEPPER = required_env("PEPPER")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = env_bool("SESSION_COOKIE_SECURE", False)
    WTF_CSRF_TIME_LIMIT = None
