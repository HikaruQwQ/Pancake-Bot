import discord
from discord import app_commands
from discord.ext import commands


class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ban", description="从服务器封禁用户")
    @app_commands.checks.has_permissions(ban_members=True)
    async def ban(self, interaction, user: discord.Member, reason: str | None = None):
        if user == interaction.user:
            await interaction.response.send_message(
                "您不能封禁自己。",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)
        await user.ban(reason=reason)
        await interaction.followup.send(
            f"已封禁 {user}。",
            ephemeral=True,
        )

    @app_commands.command(name="kick", description="从服务器踢出用户")
    @app_commands.checks.has_permissions(kick_members=True)
    async def kick(self, interaction, user: discord.Member, reason: str | None = None):
        if user == interaction.user:
            await interaction.response.send_message(
                "您不能踢出自己。",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)
        await user.kick(reason=reason)
        await interaction.followup.send(
            f"已踢出 {user}。",
            ephemeral=True,
        )


async def setup(bot):
    await bot.add_cog(Moderation(bot))
