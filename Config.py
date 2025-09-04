from dotenv import load_dotenv
import os

load_dotenv()


class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    ADMIN_ID = int(os.getenv("AMDIN_ID"))
    BOT_USERNAME = os.getenv("BOT_USERNAME")
    DEFAULT_ADMIN_USERNAME = os.getenv("DEFAULT_ADMIN_USERNAME")
    DEFAULT_REFERRAL_LINK = os.getenv("DEFAULT_REFERRAL_LINK")
