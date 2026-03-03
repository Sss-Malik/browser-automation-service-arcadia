import os

def get_anticaptcha_api_key() -> str:
    try:
        return os.environ["ANTICAPTCHA_API_KEY"]
    except KeyError:
        raise RuntimeError("ANTICAPTCHA_API_KEY is not set")