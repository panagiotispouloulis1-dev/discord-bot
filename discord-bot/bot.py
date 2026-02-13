import discord
from discord.ext import commands
from discord.ui import View, Button

# ================== BOT TOKEN ==================
TOKEN = "PASTE_YOUR_DISCORD_BOT_TOKEN_HERE"
# ===============================================

# ================== INTENTS ==================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
# =============================================

bot = commands.Bot(command_prefix="!", intents=intents)

# ================== SETTINGS ==================
TICKET_CATEGORY_NAME = "Tickets"   # create this category in your server
STAFF_ROLE_NAME = "Staff"          # optional (create if you want staff access)
# ==============================================

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

# ================== TICKET VIEW ==================
class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Support", emoji="📞", style=discord.ButtonStyle.primary)
    async def support(self, interaction: discord.Interaction, button: Button):
        await create_ticket(interaction, "support")

    @discord.ui.button(label="Purchase", emoji="💰", style=discord.ButtonStyle.success)
    async def purchase(self, interaction: discord.Interaction, button: Button):
        await create_ticket(interaction, "purchase")

# ================== CREATE TICKET ==================
async def create_ticket(interaction: discord.Interaction, ticket_type: str):
    guild = interaction.guild
    user = interaction.user

    category = discord.utils.get(guild.categories, name=TICKET_CATEGORY_NAME)
    if not category:
        await interaction.response.send_message(
            "❌ Ticket category not found. Create one named **Tickets**.",
            ephemeral=True
        )
        return

    # Prevent multiple tickets
    for channel in category.channels:
        if channel.topic == str(user.id):
            await interaction.response.send_message(
                "⚠️ You already have an open ticket.",
                ephemeral=True
            )
            return

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
    }

    staff_role = discord.utils.get(guild.roles, name=STAFF_ROLE_NAME)
    if staff_role:
        overwrites[staff_role] = discord.PermissionOverwrite(
            read_messages=True,
            send_messages=True
        )

    channel = await guild.create_text_channel(
        name=f"{ticket_type}-{user.name}",
        category=category,
        topic=str(user.id),
        overwrites=overwrites
    )

    embed = discord.Embed(
        title="Verified Vault",
        description=(
            "🔔 **Please be patient while your ticket is being reviewed.**\n\n"
            "🚫 **DO NOT SPAM** in your ticket.\n"
            "🚫 **DO NOT PING Staff Team.**\n"
            "⚠️ Any trolling will result in a **24-hour timeout**."
        ),
        color=0x9b59b6
    )

    await channel.send(content=user.mention, embed=embed)
    await interaction.response.send_message(
        f"✅ Your ticket has been created: {channel.mention}",
        ephemeral=True
    )

# ================== PANEL COMMAND ==================
@bot.command()
@commands.has_permissions(administrator=True)
async def panel(ctx):
    embed = discord.Embed(
        title="Verified Vault",
        description=(
            "📞 **Support Ticket**\n"
            "Press 📞 to ask anything or get help.\n\n"
            "💰 **Purchase Ticket**\n"
            "Press 💰 to buy our software."
        ),
        color=0x9b59b6
    )

    await ctx.send(embed=embed, view=TicketView())

# ================== RUN BOT ==================
bot.run("")
