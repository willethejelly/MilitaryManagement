
import os
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

from services.personnel_service import PersonnelService

import asyncio

load_dotenv()

DATA_MANAGER_ROLE_ID = int(os.getenv("DATA_MANAGER_ROLE_ID"))

class PersonnelCommands(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.personnel_service = PersonnelService()

    async def data_manager_check(self, interaction: discord.Interaction):
        if not isinstance(interaction.user, discord.Member):
            return False

        return any(
            role.id == DATA_MANAGER_ROLE_ID
            for role in interaction.user.roles
        )
    
    @app_commands.command(
        name="profile",
        description="View someone's ORBAT profile"
    )
    @app_commands.describe(
        member="The person whose profile you want to view"
    )
    async def profile(
        self,
        interaction: discord.Interaction,
        member: discord.Member
    ):

        await interaction.response.defer(ephemeral=True)

        try:
            personnel = await asyncio.to_thread(
            self.personnel_service.find_personnel,
            str(member.id)
            )

            if personnel is None:
                await interaction.edit_original_response(
                    content=f"{member.mention} could not be found in the ORBAT."
                )
                return

            embed = discord.Embed(
                title=f"{personnel.alias}'s Profile",
                color=discord.Color.blue()
            )

            embed.set_thumbnail(
                url=member.display_avatar.url
            )

            embed.add_field(
                name="Roblox Username",
                value=personnel.roblox_username or "Not set",
                inline=True
            )

            embed.add_field(
                name="Rank",
                value=personnel.rank or "Not set",
                inline=True
            )

            embed.add_field(
                name="Alias",
                value=personnel.alias or "Not set",
                inline=True
            )

            embed.add_field(
                name="Unit",
                value=personnel.unit or "Not set",
                inline=True
            )

            embed.add_field(
                name="Region",
                value=personnel.region or "Not set",
                inline=True
            )

            embed.add_field(
                name="Last Event",
                value=personnel.last_event or "Not set",
                inline=True
            )

            embed.add_field(
                name="EP",
                value=str(personnel.ep),
                inline=True
            )

            embed.add_field(
                name="TP",
                value=str(personnel.tp),
                inline=True
            )

            embed.add_field(
                name="PR",
                value=str(personnel.pr),
                inline=True
            )

            embed.add_field(
                name="Promotion",
                value=str(personnel.promotion),
                inline=True
            )

            embed.add_field(
                name="Strikes",
                value=str(personnel.strikes),
                inline=True
            )

            embed.add_field(
                name="LOA",
                value=str(personnel.loa),
                inline=True
            )

            embed.add_field(
                name="Medical Certification",
                value=personnel.medical_certification or "Not set",
                inline=False
            )

            embed.set_footer(
                text="Military Management | ORBAT"
            )

            await interaction.edit_original_response(
                embed=embed
            )

        except Exception as error:
            print(f"Profile command error: {error}")
    
            await interaction.edit_original_response(
                content="Something went wrong retrieving this profile."
            )

    @app_commands.command(
        name="modify",
        description="Modify a user in the ORBAT"
    )
    @app_commands.describe(
        member="The user you want to modify",
        field="The field you want to change",
        value="The new value"
    )
    @app_commands.choices(field=[
        app_commands.Choice(name="Roblox username", value="Roblox_Username"),
        app_commands.Choice(name="Rank", value="Rank"),
        app_commands.Choice(name="Alias", value="Alias"),
        app_commands.Choice(name="Unit", value="Unit"),
        app_commands.Choice(name="EP", value="EP"),
        app_commands.Choice(name="TP", value="TP"),
        app_commands.Choice(name="PR", value="PR"),
        app_commands.Choice(name="Last event", value="last_event"),
        app_commands.Choice(name="Promotion", value="Promotion"),
        app_commands.Choice(name="Strikes", value="Strikes"),
        app_commands.Choice(name="LOA", value="LOA"),
        app_commands.Choice(name="Region", value="Region"),
        app_commands.Choice(name="Medical certification", value="Medical_Certification"),
    ])
    async def modify(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        field: app_commands.Choice[str],
        value: str
    ):

        if not await self.data_manager_check(interaction):
            await interaction.response.send_message(
                "You don't have permission to use this command.",
                ephemeral=True
                )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            personnel = await asyncio.to_thread(self.personnel_service.find_personnel, str(member.id))

            if personnel is None:
                await interaction.edit_original_response(
                    content=f"{member.mention} could not be found in the ORBAT."
                )
                return

            integer_fields = ["EP", "TP", "PR", "Strikes"]
            boolean_fields = ["Promotion", "LOA"]

            if field.value in integer_fields:
                new_value = int(value)

                if new_value < 0:
                    raise ValueError("Numbers cannot be negative.")

            elif field.value in boolean_fields:
                normalized = value.lower().strip()

                if normalized not in ["true", "false"]:
                    raise ValueError("Enter true or false.")

                new_value = normalized == "true"

            else:
                new_value = value.strip()

                if not new_value:
                    raise ValueError("Value cannot be empty.")

            old_value = getattr(personnel, field.value.lower())
            
            await asyncio.to_thread(
                self.personnel_service.modify_personnel,
                str(member.id),
                field.value,
                new_value
            )

            await interaction.edit_original_response(
                content=f"Successfully updated **{field.name}** for {member.mention}.\n"
                f"Previous value: **{old_value}**\n"
                f"New value: **{new_value}**"
            )

        except ValueError as error:
            await interaction.edit_original_response(
                content=f"Could not modify user: {error}"
            )

        except Exception as error:
            print(f"Modify command error: {error}")

            await interaction.edit_original_response(
                content="An unexpected error occurred."
            )
    
    @app_commands.command(
        name="convert_ep",
        description="Convert 4 EP into 1 TP"
    )
    async def convert_ep(self, interaction: discord.Interaction):

        await interaction.response.defer(ephemeral=True)

        try:
            new_ep, new_tp = await asyncio.to_thread(
                self.personnel_service.convert_ep,
                str(interaction.user.id)
            )

            await interaction.followup.send(
                f"**Conversion successful!**\n\n"
                f"You converted 4 EP into 1 TP.\n"
                f"Remaining EP: **{new_ep}**\n"
                f"Total TP: **{new_tp}**",
                ephemeral=True
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )

        except Exception as error:
            print(f"EP conversion error: {error}")

            await interaction.followup.send(
                "Something went wrong during the conversion.",
                ephemeral=True
            )



async def setup(bot):
    await bot.add_cog(PersonnelCommands(bot))
