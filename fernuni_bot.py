import asyncio
import logging
import os

import discord
from discord import Game, Intents, Thread
from discord.app_commands import Group
from discord.ext import commands
from dotenv import load_dotenv

from models import Settings
from view_manager import ViewManager

# .env file is necessary in the same directory, that contains several strings.
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("DISCORD_GUILD"))
ACTIVITY = os.getenv("DISCORD_ACTIVITY")
OWNER = int(os.getenv("DISCORD_OWNER"))
PIN_EMOJI = "📌"
THREAD_NOTIFICATION_RETRIES = 5

intents = Intents.default()
extensions = [
    "welcome",
    "xkcd",
    "mod_mail",
    "module_information",
    "links",
    "appointments",
    "text_commands",
    "news",
    "learninggroups",
]
# ["polls", "timer", "voice"]
_log = logging.getLogger("discord.boty")


class Boty(commands.Bot):
    def __init__(self, *args, initial_extensions: list[str], **kwargs):
        super().__init__(*args, **kwargs)
        self.initial_extensions: list[str] = initial_extensions
        self.view_manager: ViewManager = ViewManager(self)

    async def setup_hook(self) -> None:
        await self.tree.sync()
        for extension in self.initial_extensions:
            await self.load_extension(f"extensions.{extension}")
            _log.info("Module %s loaded", extension)
        await self.sync_slash_commands_for_guild(GUILD_ID)

    async def sync_slash_commands_for_guild(self, guild_id):
        guild = discord.Object(id=guild_id)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)

    async def get_slash_commands_for_guild(self, guild_id, command=None):
        guild = discord.Object(id=guild_id)
        commands = [self.tree.get_command(command, guild=guild)] if command else self.tree.get_commands(guild=guild)
        commands.sort(key=lambda e: f"a{e.name}" if isinstance(e, Group) else f"b{e.name}")
        return commands

    async def on_ready(self):
        self.view_manager.on_ready()
        _log.info("Client started!")

    @staticmethod
    def get_settings(guild_id: int) -> Settings:
        return Settings.get(Settings.guild_id == guild_id)

    @staticmethod
    def dt_format():
        return "%d.%m.%Y %H:%M"


bot = Boty(
    command_prefix=")", help_command=None, activity=Game(ACTIVITY), owner_id=OWNER, intents=intents, initial_extensions=extensions
)


def get_reaction(reactions):
    """Returns the reaction, that is equal to the specified PIN_EMOJI,
    or if that reaction does not exist in list of reactions, None will be returned"""

    for reaction in reactions:
        if reaction.emoji == PIN_EMOJI:
            return reaction
    return None


async def pin_message(message):
    """Pin the given message, if it is not already pinned"""

    if not message.pinned:
        await message.pin()


async def unpin_message(message):
    """Unpin the given message, if it is pinned, and it has no pin reaction remaining."""

    if message.pinned:
        reaction = get_reaction(message.reactions)
        if reaction is None:
            await message.unpin()


@bot.event
async def on_raw_reaction_add(payload):
    if payload.user_id == bot.user.id:
        return

    if payload.emoji.name == PIN_EMOJI:
        channel = await bot.fetch_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        await pin_message(message)


@bot.event
async def on_raw_reaction_remove(payload):
    if payload.emoji.name == PIN_EMOJI:
        channel = await bot.fetch_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        await unpin_message(message)


@bot.event
async def on_thread_create(thread: Thread) -> None:
    """Pings the notification role in new threads. Discord rejects messages in a thread until the starter message of
    the thread creator was sent, which might happen after this event, so sending is retried a few times."""

    thread_notification_role_id = bot.get_settings(thread.guild.id).thread_notification_role_id
    for attempt in range(THREAD_NOTIFICATION_RETRIES):
        try:
            msg = await thread.send(f"<@&{thread_notification_role_id}>")
        except discord.HTTPException as e:
            _log.debug("Thread notification for %s failed (attempt %d): %s", thread.id, attempt + 1, e)
            await asyncio.sleep(attempt + 1)
        else:
            await msg.delete()
            return

    _log.warning("Thread notification for %s failed after %d attempts", thread.id, THREAD_NOTIFICATION_RETRIES)


if __name__ == "__main__":
    bot.run(TOKEN)
