import logging

import discord
from discord.ext import commands
from dotenv import load_dotenv

from config import get_env, require_env
from cogs.giveaways import GiveawayView
from database import db


load_dotenv()

TOKEN = require_env("BOT_TOKEN")
DATABASE_PATH = get_env("DATABASE_PATH", "data/bot.db")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True


class PancakeBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.db_path = DATABASE_PATH

    async def setup_hook(self):
        await db.init_db(self.db_path)
        await self.load_extension("cogs.moderation")
        await self.load_extension("cogs.giveaways")
        self.add_view(GiveawayView())
        await self.tree.sync()


bot = PancakeBot()


@bot.event
async def on_ready():
    logging.info("已以 %s 身份登入", bot.user)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    bot.run(TOKEN)
