
import discord
from discord.ext import commands
from discord import app_commands

import os
import asyncio

from services.personnel_service import PersonnelService
from services.request_service import RequestService

DATA_MANAGER_ROLE_ID = int(os.getenv("DATA_MANAGER_ROLE_ID"))

class RequestApprovalView(discord.ui.View):

    def __init__(self, request_id, personnel_service, request_service):
        super().__init__(timeout=None)

        self.request_id = str(request_id).strip()
        self.personnel_service = personnel_service
        self.request_service = request_service

    async def is_data_manager(self, interaction: discord.Interaction):

        if not isinstance(interaction.user, discord.Member):
            return False

        return any(
            role.id == DATA_MANAGER_ROLE_ID
            for role in interaction.user.roles
        )

    @discord.ui.button(
        label="Approve",
        style=discord.ButtonStyle.success,
        custom_id="orbat:approve"
    )
    async def approve(
    self,
    interaction: discord.Interaction,
    button: discord.ui.Button
    ):
        if not await self.is_data_manager(interaction):
            await interaction.response.send_message(
                "You are not authorized to approve requests.",
                ephemeral=True
            )
            return
        
        request = await asyncio.to_thread(
            self.request_service.get_request,
            self.request_id
        )

        if request is None:
            await interaction.response.send_message(
                "This request is none",
                ephemeral=True
            )
            return
        
        if request["status"] != "pending":
            await interaction.response.send_message(
                "This request has already been processed.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            if request["type"] == "addition":

                details = request["requirements"]

                await asyncio.to_thread(
                    self.personnel_service.add_personnel,
                    request["member_id"],
                    details["roblox_username"],
                    details["rank"],
                    details["alias"],
                    details["region"],
                    details["medical_certification"]
                )

                result_message = (
                    f"**ORBAT Addition Request #{self.request_id} APPROVED**\n"
                    f"Approved by: {interaction.user.mention}\n\n"
                    f"Roblox Username: **{details['roblox_username']}**\n"
                    f"Rank: **{details['rank']}**\n"
                    f"Alias: **{details['alias']}**\n"
                    f"Region: **{details['region']}**\n"
                    f"Medical Certification: **{details['medical_certification'] or 'None'}**"
                )

            elif request["type"] == "points":

                member_id = request["member_id"]
                field = request["field"]
                amount = request["amount"]

                old_value, new_value = await asyncio.to_thread(
                    self.personnel_service.add_points,
                    member_id,
                    field,
                    amount
                )

                result_message = (
                    f"**Request #{self.request_id} APPROVED**\n"
                    f"Approved by: {interaction.user.mention}\n\n"
                    f"Added: **+{amount} {field}**\n"
                    f"Previous value: **{old_value}**\n"
                    f"New value: **{new_value}**"
                )
            elif request["type"] == "promotion":

                requirements = request["requirements"]

                # Verify all requirements are met
                failed = [
                    field for field, data in requirements.items()
                    if data["met"] is not True
                ]

                if failed:
                    raise ValueError(
                        f"Promotion requirements not met: {', '.join(failed)}"
                    )

                deductions = []

                # Deduct required points
                for field, data in requirements.items():
                
                    required = data["required"]

                    if field in ["EP", "TP", "PR"] and required > 0:
                    
                        old_value, new_value = await asyncio.to_thread(
                            self.personnel_service.remove_points,
                            request["member_id"],
                            field,
                            required
                        )

                        deductions.append(
                            f"{field}: {old_value} → {new_value} (-{required})"
                        )

                # Apply promotion
                await asyncio.to_thread(
                    self.personnel_service.modify_personnel,
                    request["member_id"],
                    "Rank",
                    request["value"]
                )

                result_message = (
                    f"**Promotion Request #{self.request_id} APPROVED**\n"
                    f"Approved by: {interaction.user.mention}\n\n"
                    f"Previous rank: **{request['current_rank']}**\n"
                    f"New rank: **{request['value']}**\n"
                    f"Unit: **{request['unit']}**\n\n"
                    f"**Points deducted:**\n"
                    + ("\n".join(deductions) if deductions else "No points required.")
                )
            else:

                await asyncio.to_thread(
                    self.personnel_service.modify_personnel,
                    request["member_id"],
                    request["field"],
                    request["value"]
                )

                result_message = (
                    f"**Request #{self.request_id} APPROVED**\n"
                    f"Approved by: {interaction.user.mention}\n\n"
                    f"Changed **{request['field']}** "
                    f"to **{request['value']}**"
                )

            embed = interaction.message.embeds[0]

            embed.color = discord.Color.green()
            embed.title = f"Request #{self.request_id} APPROVED"
            embed.add_field(
                name="Approval details",
                value=result_message,
                inline=False
            )
            embed.set_footer(
                text=f"Approved by {interaction.user.display_name}"
            )
            
            await interaction.message.edit(
                embed=embed,
                view=None
            )

            await asyncio.to_thread(
                self.request_service.update_status,
                self.request_id,
                "approved",
                interaction.user.id
            )

            await interaction.followup.send(
                "Request approved successfully!",
                ephemeral=True
            )

        except Exception as error:
            print(f"Approval error: {error}")

            await interaction.followup.send(
                "Something went wrong while approving the request.",
                ephemeral=True
            )


    @discord.ui.button(
        label="Deny",
        style=discord.ButtonStyle.danger,
        custom_id="orbat:deny"
    )
    async def deny(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        
        
        if not await self.is_data_manager(interaction):
            await interaction.response.send_message(
                "You are not authorized to approve requests.",
                ephemeral=True
            )
            return
        
        await interaction.response.defer()
        
        request = await asyncio.to_thread(
            self.request_service.get_request,
            self.request_id
        )

        if request is None or request["status"] != "pending":
            await interaction.response.send_message(
                "This request has already been processed.",
                ephemeral=True
            )
            return

        await asyncio.to_thread(
            self.request_service.update_status,
            self.request_id,
            "denied",
            interaction.user.id
        )

        await interaction.edit_original_response(
            content=(
                f"**Request #{self.request_id} DENIED**\n"
                f"Denied by: {interaction.user.mention}"
            ),
            embed=None,
            view=None
        )
    @discord.ui.button(
    label="Cancel Request",
    style=discord.ButtonStyle.danger,
    emoji="✖",
    custom_id="orbat:cancel"
    )
    async def cancel_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        await self.cancel(interaction, button)
        
    async def cancel(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        request = await asyncio.to_thread(
            self.request_service.get_request,
            self.request_id
        )
        
        await interaction.response.defer()

        if request is None or request["status"] != "pending":
            await interaction.response.send_message(
                "This request has already been processed.",
                ephemeral=True
            )
            return

        is_manager = await self.is_data_manager(interaction)

        is_requester = (
            str(interaction.user.id) ==
            str(request["requester_id"])
        )

        if not is_manager and not is_requester:
            await interaction.response.send_message(
                "You can only cancel your own requests.",
                ephemeral=True
            )
            return

        await asyncio.to_thread(
            self.request_service.update_status,
            self.request_id,
            "cancelled",
            interaction.user.id
        )

        await interaction.response.edit_message(
            content=(
                f"**Request #{self.request_id} CANCELLED**\n"
                f"Cancelled by: {interaction.user.mention}"
            ),
            embed=None,
            view=None
        )



class RequestCommands(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.personnel_service = PersonnelService()
        self.request_service = RequestService()

    @app_commands.command(
    name="request_change",
    description="Request a change to the ORBAT"
    )
    @app_commands.describe(
        field="The field you want changed",
        value="The new value",
        reason="Why should this change be made?",
        evidence="Optional image showing proof"
    )
    @app_commands.choices(field=[
        app_commands.Choice(name="Roblox username", value="Roblox_Username"),
        app_commands.Choice(name="Rank", value="Rank"),
        app_commands.Choice(name="Alias", value="Alias"),
        app_commands.Choice(name="EP", value="EP"),
        app_commands.Choice(name="TP", value="TP"),
        app_commands.Choice(name="PR", value="PR"),
        app_commands.Choice(name="Strikes", value="Strikes"),
        app_commands.Choice(name="Region", value="Region"),
    ])
    async def request_change(
        self,
        interaction: discord.Interaction,
        field: app_commands.Choice[str],
        value: str,
        reason: str = None,
        evidence: discord.Attachment = None
    ):

        await interaction.response.defer(ephemeral=True)

        try:
            personnel = await asyncio.to_thread(
                self.personnel_service.find_personnel,
                str(interaction.user.id)
            )

            if personnel is None:
                await interaction.edit_original_response(
                    content="You don't have a personnel record in the ORBAT."
                )
                return

            value = value.strip()

            if not value:
                await interaction.edit_original_response(
                    content="You cannot submit an empty value."
                )
                return

            if evidence and (
                not evidence.content_type
                or not evidence.content_type.startswith("image/")
            ):
                await interaction.edit_original_response(
                    content="Proof must be an image."
                )
                return
            
            request = {
                "type": "change",
                "member_id": str(interaction.user.id),
                "requester_id": str(interaction.user.id),
                "field": field.value,
                "value": value,
                "reason": reason.strip() if reason else "No reason provided.",
                "evidence": evidence.url if evidence else None,
                "evidence_type": evidence.content_type if evidence else None,
                "status": "pending"
            }

            request_id = await asyncio.to_thread(
                self.request_service.create_request,
                request
            )

            channel = interaction.channel

            if not isinstance(interaction.channel, discord.TextChannel):
                await interaction.edit_original_response(
                content="This command must be used in a server text channel."
                )
                return

            embed = discord.Embed(
                title=f"ORBAT Change Request #{request_id}",
                color=discord.Color.orange()
            )

            embed.add_field(
                name="Requested by",
                value=interaction.user.mention
            )

            embed.add_field(
                name="Field",
                value=field.name
            )

            embed.add_field(
                name="Requested value",
                value=value
            )

            embed.add_field(
                name="Reason",
                value=request["reason"],
                inline=False
            )

            if evidence:
                embed.add_field(
                    name="Proof",
                    value=f"[View evidence]({evidence.url})",
                    inline=False
                )

                if evidence.content_type.startswith("image/"):
                    embed.set_image(url=evidence.url)

            embed.set_footer(text="Awaiting Data Manager approval")

            view = RequestApprovalView(
                request_id,
                self.personnel_service,
                self.request_service
            )

            message = await channel.send(
                content=f"<@&{DATA_MANAGER_ROLE_ID}>",
                embed=embed,
                view=view,
                allowed_mentions=discord.AllowedMentions(
                    roles=True
                )
            )

            await asyncio.to_thread(
                self.request_service.save_message_id,
                request_id,
                message.id
            )

            await interaction.edit_original_response(
                content="Your request has been submitted for review!"
            )

        except Exception as error:
            print(f"Request submission error: {error}")

            await interaction.edit_original_response(
                content="Something went wrong submitting your request."
            )
            
    @app_commands.command(
    name="request_points",
    description="Request additional EP, TP or PR"
    )
    @app_commands.describe(
        field="Which points do you want to request?",
        amount="How many points?",
        reason="Why should you receive these points?",
        evidence="Image showing proof"
    )
    @app_commands.choices(field=[
        app_commands.Choice(name="EP", value="EP"),
        app_commands.Choice(name="TP", value="TP"),
        app_commands.Choice(name="PR", value="PR"),
    ])
    async def request_points(
        self,
        interaction: discord.Interaction,
        field: app_commands.Choice[str],
        amount: int,
        reason: str = None,
        evidence: discord.Attachment = None
    ):

        await interaction.response.defer(ephemeral=True)

        try:
            if amount <= 0:
                await interaction.edit_original_response(
                    content="You must request at least 1 point."
                )
                return

            personnel = await asyncio.to_thread(
                self.personnel_service.find_personnel,
                str(interaction.user.id)
            )

            if personnel is None:
                await interaction.edit_original_response(
                    content="You don't have a personnel record in the ORBAT."
                )
                return

            if evidence and (
                not evidence.content_type
                or not evidence.content_type.startswith("image/")
            ):
                await interaction.edit_original_response(
                    content="Proof must be an image."
                )
                return

            request = {
                "type": "points",
                "member_id": str(interaction.user.id),
                "requester_id": str(interaction.user.id),
                "field": field.value,
                "amount": amount,
                "reason": reason.strip() if reason else "No reason provided.",
                "evidence": evidence.url if evidence else None,
                "evidence_type": evidence.content_type if evidence else None,
                "status": "pending"
            }

            request_id = await asyncio.to_thread(
                self.request_service.create_request,
                request
            )

            channel = interaction.channel
            
            if not isinstance(interaction.channel, discord.TextChannel):
                await interaction.edit_original_response(
                content="This command must be used in a server text channel."
                )
                return

            embed = discord.Embed(
                title=f"Point Addition Request #{request_id}",
                color=discord.Color.orange()
            )

            embed.add_field(
                name="Requested by",
                value=interaction.user.mention
            )

            embed.add_field(
                name="Amount",
                value=f"+{amount} {field.value}"
            )

            embed.add_field(
                name="Reason",
                value=request["reason"],
                inline=False
            )

            if evidence:
                embed.add_field(
                    name="Proof",
                    value=f"[View evidence]({evidence.url})",
                    inline=False
                )

                if evidence.content_type.startswith("image/"):
                    embed.set_image(url=evidence.url)

            embed.set_footer(text="Awaiting Data Manager approval")

            view = RequestApprovalView(
                request_id,
                self.personnel_service,
                self.request_service
            )

            message = await channel.send(
                content=f"<@&{DATA_MANAGER_ROLE_ID}>",
                embed=embed,
                view=view,
                allowed_mentions=discord.AllowedMentions(
                    roles=True
                )
            )

            await asyncio.to_thread(
                self.request_service.save_message_id,
                request_id,
                message.id
            )

            await interaction.edit_original_response(
                content="Your point request has been submitted!"
            )

        except Exception as error:
            print(f"Point request error: {error}")

            await interaction.edit_original_response(
                content="Something went wrong submitting your request."
            )

            
    async def promotion_rank_autocomplete(
        self,
        interaction: discord.Interaction,
        current: str
    ):

        personnel = await asyncio.to_thread(
            self.personnel_service.find_personnel,
            str(interaction.user.id)
        )

        if personnel is None:
            return []

        options = await asyncio.to_thread(
            self.personnel_service.get_promotion_options,
            personnel.rank
        )

        return [
            app_commands.Choice(name=rank, value=rank)
            for rank in options
            if current.lower() in rank.lower()
        ][:25]

    
    @app_commands.command(
        name="promotion_request",
        description="Request a promotion to the next rank"
    )
    @app_commands.describe(
        requested_rank="The rank you want to be promoted to",
        reason="Why do you deserve this promotion?",
        proof="Optional screenshot as proof"
    )
    @app_commands.autocomplete(
        requested_rank=promotion_rank_autocomplete
    )
    async def promotion_request(
        self,
        interaction: discord.Interaction,
        requested_rank: str,
        reason: str = None,
        proof: discord.Attachment = None
    ):

        await interaction.response.defer(ephemeral=True)

        try:
            member_id = str(interaction.user.id)

            personnel = await asyncio.to_thread(
                self.personnel_service.find_personnel,
                member_id
            )

            if personnel is None:
                await interaction.edit_original_response(
                    content="You don't have a personnel record in the ORBAT."
                )
                return

            rule = await asyncio.to_thread(
                self.personnel_service.get_promotion_rule,
                personnel.rank,
                requested_rank
            )

            if rule is None:
                await interaction.edit_original_response(
                    content="That promotion is not available for your current rank."
                )
                return

            requirements = await asyncio.to_thread(
                self.personnel_service.check_promotion_requirements,
                personnel,
                rule
            )
            
            if proof and (
                not proof.content_type
                or not proof.content_type.startswith("image/")
            ):
                await interaction.edit_original_response(
                    content="Proof must be an image."
                )
                return
            
            request = {
                "type": "promotion",
                "member_id": member_id,
                "requester_id": member_id,
                "field": "Rank",
                "value": requested_rank,
                "current_rank": personnel.rank,
                "unit": personnel.unit,
                "reason": reason.strip() if reason else "No reason provided.",
                "evidence": proof.url if proof else None,
                "evidence_type": proof.content_type if proof else None,
                "requirements": requirements,
                "status": "pending"
            }

            request_id = await asyncio.to_thread(
                self.request_service.create_request,
                request
            )

            channel = interaction.channel
                        
            if not isinstance(interaction.channel, discord.TextChannel):
                await interaction.edit_original_response(
                content="This command must be used in a server text channel."
                )
                return

            embed = discord.Embed(
                title=f"Promotion Request #{request_id}",
                color=discord.Color.orange()
            )

            embed.add_field(
                name="Requested by",
                value=interaction.user.mention
            )

            embed.add_field(
                name="Current Rank",
                value=personnel.rank
            )

            embed.add_field(
                name="Requested Rank",
                value=requested_rank
            )

            embed.add_field(
                name="Unit",
                value=personnel.unit or "Not assigned"
            )

            embed.add_field(
                name="Requirements",
                value="\n".join(
                    f"**{field}:** "
                    f"{data['current']} / {data['required']} "
                    f"{'✅' if data['met'] is True else '❌' if data['met'] is False else '⚠️'}"
                    for field, data in requirements.items()
                ),
                inline=False
            )

            failed = [
                field for field, data in requirements.items()
                if data["met"] is False
            ]

            unverified = [
                field for field, data in requirements.items()
                if data["met"] is None
            ]

            if failed:
                embed.add_field(
                    name="Eligibility",
                    value="❌ Does not meet all requirements",
                    inline=False
                )
            elif unverified:
                embed.add_field(
                    name="Eligibility",
                    value="⚠️ Some requirements need verification",
                    inline=False
                )
            else:
                embed.add_field(
                    name="Eligibility",
                    value="✅ Meets all requirements",
                    inline=False
                )

            embed.add_field(
                name="Reason",
                value=request["reason"],
                inline=False
            )

            if proof is not None:
                embed.add_field(
                    name="Evidence",
                    value=proof.url,
                    inline=False
                )

                if (
                    proof.content_type
                    and proof.content_type.startswith("image/")
                ):
                    embed.set_image(url=proof.url)

            view = RequestApprovalView(
                request_id,
                self.personnel_service,
                self.request_service
            )

            message = await channel.send(
                content=f"<@&{DATA_MANAGER_ROLE_ID}>",
                embed=embed,
                view=view,
                allowed_mentions=discord.AllowedMentions(
                    roles=True
                )
            )

            await asyncio.to_thread(
                self.request_service.save_message_id,
                request_id,
                message.id
            )

            await interaction.edit_original_response(
                content="Your promotion request has been submitted!"
            )

        except Exception as error:
            print(f"Promotion request error: {error}")

            await interaction.edit_original_response(
                content="Something went wrong submitting your promotion request."
            )
    async def all_rank_autocomplete(
            self,
            interaction: discord.Interaction,
            current: str
        ):
        ranks = await asyncio.to_thread(
            self.personnel_service.get_all_ranks
        )

        return [
            app_commands.Choice(name=rank, value=rank)
            for rank in ranks
            if current.lower() in rank.lower()
        ][:25]


    @app_commands.command(
        name="request_addition",
        description="Request to be added to the ORBAT"
    )
    @app_commands.describe(
        roblox_user="Your Roblox username",
        rank="Your starting rank",
        alias="Your lore name",
        region="Your region",
        medical_certification="Your medical certification (optional)",
        proof="Optional image showing proof"
    )
    @app_commands.choices(region=[
        app_commands.Choice(name="North America (NA)", value="NA"),
        app_commands.Choice(name="Europe (EU)", value="EU"),
        app_commands.Choice(name="Asia Pacific (APAC)", value="APAC"),
    ])
    @app_commands.autocomplete(rank=all_rank_autocomplete)
    async def request_addition(
        self,
        interaction: discord.Interaction,
        roblox_user: str,
        rank: str,
        alias: str,
        region: app_commands.Choice[str],
        medical_certification: str = None,
        proof: discord.Attachment = None
    ):

        await interaction.response.defer(ephemeral=True)

        try:
            member_id = str(interaction.user.id)

            # Prevent duplicate personnel
            existing = await asyncio.to_thread(
                self.personnel_service.find_personnel,
                member_id
            )

            if existing is not None:
                await interaction.edit_original_response(
                    content="You already have a personnel record in the ORBAT."
                )
                return

            roblox_user = roblox_user.strip()
            alias = alias.strip()
            medical_certification = (
                medical_certification.strip()
                if medical_certification else ""
            )

            if not roblox_user or not alias:
                await interaction.edit_original_response(
                    content="Roblox username and alias cannot be empty."
                )
                return

            # Validate rank against available ranks
            ranks = await asyncio.to_thread(
                self.personnel_service.get_all_ranks
            )

            if rank not in ranks:
                await interaction.edit_original_response(
                    content="Invalid rank. Please select a rank from the autocomplete."
                )
                return

            # Validate proof
            if proof and (
                not proof.content_type
                or not proof.content_type.startswith("image/")
            ):
                await interaction.edit_original_response(
                    content="Proof must be an image."
                )
                return

            request = {
                "type": "addition",
                "member_id": member_id,
                "requester_id": member_id,
                "field": "",
                "value": "",
                "requirements": {
                    "roblox_username": roblox_user,
                    "rank": rank,
                    "alias": alias,
                    "region": region.value,
                    "medical_certification": medical_certification
                },
                "reason": "ORBAT addition request",
                "evidence": proof.url if proof else None,
                "evidence_type": proof.content_type if proof else None,
                "status": "pending"
            }

            request_id = await asyncio.to_thread(
                self.request_service.create_request,
                request
            )

            channel = interaction.channel
                        
            if not isinstance(interaction.channel, discord.TextChannel):
                await interaction.edit_original_response(
                content="This command must be used in a server text channel."
                )
                return

            embed = discord.Embed(
                title=f"ORBAT Addition Request #{request_id}",
                color=discord.Color.orange()
            )

            embed.add_field(
                name="Requested by",
                value=interaction.user.mention,
                inline=False
            )

            embed.add_field(
                name="Roblox Username",
                value=roblox_user
            )

            embed.add_field(
                name="Rank",
                value=rank
            )

            embed.add_field(
                name="Lore Name (Alias)",
                value=alias
            )

            embed.add_field(
                name="Region",
                value=region.value
            )

            embed.add_field(
                name="Medical Certification",
                value=medical_certification or "None",
                inline=False
            )

            if proof:
                embed.add_field(
                    name="Certificate Proof",
                    value=f"[View evidence]({proof.url})",
                    inline=False
                )
                embed.set_image(url=proof.url)

            embed.set_footer(
                text="Awaiting Data Manager approval"
            )

            view = RequestApprovalView(
                request_id,
                self.personnel_service,
                self.request_service
            )

            message = await channel.send(
                content=f"<@&{DATA_MANAGER_ROLE_ID}>",
                embed=embed,
                view=view,
                allowed_mentions=discord.AllowedMentions(roles=True)
            )

            await asyncio.to_thread(
                self.request_service.save_message_id,
                request_id,
                message.id
            )

            await interaction.edit_original_response(
                content="Your ORBAT addition request has been submitted for review!"
            )

        except Exception as error:
            print(f"Addition request error: {error}")

            await interaction.edit_original_response(
                content="Something went wrong submitting your addition request."
            )
            
    UNIT_OPTIONS = [
    "Primary Task Force (PTF)",
    "Emergency Medical Unit (EMU)",
    "Investigation & Forensics Unit (IFU)",
    "Research & Development Unit (RND)"
    ]
    
    async def unit_autocomplete(
    self,
    interaction: discord.Interaction,
    current: str
    ):
        return [
            app_commands.Choice(name=unit, value=unit)
            for unit in self.UNIT_OPTIONS
            if current.lower() in unit.lower()
        ][:25]
        
    
    @app_commands.command(
        name="unit_request",
        description="Request to join a different unit"
    )
    @app_commands.describe(
        unit="The unit you want to join",
        reason="Why do you want to join this unit?",
        proof="Optional image evidence"
    )
    @app_commands.autocomplete(unit=unit_autocomplete)
    async def unit_request(
        self,
        interaction: discord.Interaction,
        unit: str,
        reason: str = None,
        proof: discord.Attachment = None
    ):

        await interaction.response.defer(ephemeral=True)

        try:
            member_id = str(interaction.user.id)

            personnel = await asyncio.to_thread(
                self.personnel_service.find_personnel,
                member_id
            )

            if personnel is None:
                await interaction.edit_original_response(
                    content="You don't have a personnel record in the ORBAT."
                )
                return

            # Recruit restriction
            if personnel.rank.strip().lower() == "recruit":
                await interaction.edit_original_response(
                    content="You must be Private or above to request a unit."
                )
                return

            # Validate unit
            if unit not in self.UNIT_OPTIONS:
                await interaction.edit_original_response(
                    content="Invalid unit selected."
                )
                return

            # Prevent requesting the same unit
            if (personnel.unit or "").strip().lower() == unit.lower():
                await interaction.edit_original_response(
                    content="You are already assigned to this unit."
                )
                return

            # Validate evidence
            if proof and (
                not proof.content_type
                or not proof.content_type.startswith("image/")
            ):
                await interaction.edit_original_response(
                    content="Proof must be an image."
                )
                return

            request = {
                "type": "change",
                "member_id": member_id,
                "requester_id": member_id,
                "field": "Unit",
                "value": unit,
                "current_rank": personnel.rank,
                "unit": personnel.unit,
                "reason": reason.strip() if reason else "No reason provided.",
                "evidence": proof.url if proof else None,
                "evidence_type": proof.content_type if proof else None,
                "status": "pending"
            }

            request_id = await asyncio.to_thread(
                self.request_service.create_request,
                request
            )

            channel = interaction.channel
                        
            if not isinstance(interaction.channel, discord.TextChannel):
                await interaction.edit_original_response(
                content="This command must be used in a server text channel."
                )
                return

            embed = discord.Embed(
                title=f"Unit Transfer Request #{request_id}",
                color=discord.Color.orange()
            )

            embed.add_field(
                name="Requested by",
                value=interaction.user.mention
            )

            embed.add_field(
                name="Current Rank",
                value=personnel.rank
            )

            embed.add_field(
                name="Current Unit",
                value=personnel.unit or "Not assigned"
            )

            embed.add_field(
                name="Requested Unit",
                value=unit
            )

            embed.add_field(
                name="Reason",
                value=request["reason"],
                inline=False
            )

            if proof:
                embed.add_field(
                    name="Evidence",
                    value=f"[View evidence]({proof.url})",
                    inline=False
                )
                embed.set_image(url=proof.url)

            embed.set_footer(
                text="Awaiting Data Manager approval"
            )

            view = RequestApprovalView(
                request_id,
                self.personnel_service,
                self.request_service
            )

            message = await channel.send(
                content=f"<@&{DATA_MANAGER_ROLE_ID}>",
                embed=embed,
                view=view,
                allowed_mentions=discord.AllowedMentions(roles=True)
            )

            await asyncio.to_thread(
                self.request_service.save_message_id,
                request_id,
                message.id
            )

            await interaction.edit_original_response(
                content="Your unit transfer request has been submitted!"
            )

        except Exception as error:
            print(f"Unit request error: {error}")

            await interaction.edit_original_response(
                content="Something went wrong submitting your unit request."
            )


async def setup(bot):

    cog = RequestCommands(bot)

    await bot.add_cog(cog)

    pending = await asyncio.to_thread(
        cog.request_service.get_pending_requests
    )

    for request in pending:
    
        bot.add_view(
            RequestApprovalView(
                request["id"],
                cog.personnel_service,
                cog.request_service
            ),
            message_id=int(request["message_id"])
        )

    print(f"Restored {len(pending)} pending request views.")
