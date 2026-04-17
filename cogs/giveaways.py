import random
import time

import discord
from discord import app_commands
from discord.ext import commands, tasks

from database import db


class GiveawayView(discord.ui.View):
    def __init__(self, disabled=False):
        super().__init__(timeout=None)
        if disabled:
            for item in self.children:
                if isinstance(item, discord.ui.Button):
                    item.disabled = True

    @discord.ui.button(
        label="参加抽奖",
        style=discord.ButtonStyle.primary,
        custom_id="giveaway_join",
    )
    async def join(self, interaction, button):
        del button
        if interaction.user.bot:
            await interaction.response.send_message(
                "机器人不能参加抽奖。",
                ephemeral=True,
            )
            return

        message_id = interaction.message.id
        if not await db.is_giveaway_active(interaction.client.db_path, message_id):
            await interaction.response.send_message(
                "此抽奖已结束。",
                ephemeral=True,
            )
            return

        added = await db.add_participant(
            interaction.client.db_path,
            message_id,
            interaction.user.id,
        )
        if added:
            await interaction.response.send_message(
                "您已参与！",
                ephemeral=True,
            )
        else:
            await interaction.response.send_message(
                "您已参与。",
                ephemeral=True,
            )


class Giveaways(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_giveaways.start()

    async def cog_unload(self):
        self.check_giveaways.cancel()

    @app_commands.command(name="roll", description="创建抽奖")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def roll(self, interaction, prize: str, winners: int, timestamp: int):
        now_ts = int(time.time())
        if winners < 1:
            await interaction.response.send_message(
                "获奖者数量至少为 1。",
                ephemeral=True,
            )
            return
        if timestamp <= now_ts:
            await interaction.response.send_message(
                "时间戳必须在未来。",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title="抽奖",
            description="点击下面的按钮参与。",
            color=discord.Color.blurple(),
        )
        embed.add_field(name="奖品", value=prize, inline=False)
        embed.add_field(name="获奖者数", value=str(winners), inline=False)
        embed.add_field(name="结束时间", value=f"<t:{timestamp}:F>", inline=False)

        await interaction.response.defer(ephemeral=True)
        message = await interaction.channel.send(
            content="@everyone",
            embed=embed,
            view=GiveawayView(),
        )
        await db.create_giveaway(
            self.bot.db_path,
            message.id,
            message.channel.id,
            prize,
            winners,
            timestamp,
        )
        await interaction.followup.send("抽奖已创建。", ephemeral=True)

    @tasks.loop(minutes=1)
    async def check_giveaways(self):
        await self.bot.wait_until_ready()
        now_ts = int(time.time())
        due = await db.get_due_giveaways(self.bot.db_path, now_ts)
        for giveaway in due:
            await self._finish_giveaway(giveaway)

    async def _finish_giveaway(self, giveaway):
        participants = await db.list_participants(
            self.bot.db_path,
            giveaway["message_id"],
        )
        winners_count = giveaway["winners_count"]
        channel = self.bot.get_channel(giveaway["channel_id"])
        if not channel:
            await db.close_giveaway(self.bot.db_path, giveaway["message_id"])
            return

        if not participants:
            await channel.send(
                f"奖品 **{giveaway['prize']}** 的抽奖已结束。无人参与。"
            )
            await db.close_giveaway(self.bot.db_path, giveaway["message_id"])
            await self._disable_giveaway_message(channel, giveaway["message_id"])
            return

        winners = (
            participants
            if len(participants) <= winners_count
            else random.sample(participants, winners_count)
        )
        winner_mentions = ", ".join(f"<@{user_id}>" for user_id in winners)
        await channel.send(
            f"奖品 **{giveaway['prize']}** 的抽奖已结束。获奖者：{winner_mentions}"
        )

        for user_id in winners:
            await self._notify_winner(user_id, giveaway["prize"], channel.guild)

        await db.close_giveaway(self.bot.db_path, giveaway["message_id"])
        await self._disable_giveaway_message(channel, giveaway["message_id"])

    async def _disable_giveaway_message(self, channel, message_id):
        try:
            message = await channel.fetch_message(message_id)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return
        await message.edit(view=GiveawayView(disabled=True))

    async def _notify_winner(self, user_id, prize, guild):
        user = self.bot.get_user(user_id)
        if not user:
            try:
                user = await self.bot.fetch_user(user_id)
            except discord.NotFound:
                return

        try:
            await user.send(f"您赢得了 {guild.name} 中 **{prize}** 的抽奖。")
        except discord.Forbidden:
            pass


async def setup(bot):
    await bot.add_cog(Giveaways(bot))
