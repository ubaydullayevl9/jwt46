from dotenv import dotenv_values
from jose.constants import ALGORITHMS

config_values = dotenv_values(".env")


algorithm = config_values["ALGORITHM"]
secret_key = config_values["SECRET_KEY"]
access_token_exp_,mim = config_values["ACCESS_TOKEN_EXPIRE_MINUTES"]

