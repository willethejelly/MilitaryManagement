
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
TEST_GUILD_ID = int(os.getenv("TEST_GUILD_ID"))


class MilitaryBot(commands.Bot):

    def __init__(self):
        
        super().__init__(
            command_prefix="!",
            intents=discord.Intents.default()
        )

    async def setup_hook(self):
        await self.load_extension("commands.personnel")
        await self.load_extension("commands.requests")

        guild = discord.Object(id=TEST_GUILD_ID)

        # INSTEAD OF THIS
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        
        # SWITCH TO THIS WHEN BOT IS READY
        # await self.tree.sync()


bot = MilitaryBot()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


bot.run(TOKEN)
