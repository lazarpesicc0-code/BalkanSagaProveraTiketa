import os

# Disable audio (Render nema audioop modul)
os.environ["DISCORD_DISABLE_AUDIO"] = "1"

import discord
from discord.ext import commands, tasks


# ----------------------------------------------------
#  INTENTS
# ----------------------------------------------------
intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.messages = True
intents.message_content = True
intents.presences = True

bot = commands.Bot(command_prefix="!", intents=intents)


# ----------------------------------------------------
#   STATUS - DINAMIČAN BROJ TIKETA
# ----------------------------------------------------
@tasks.loop(seconds=15)
async def update_status():
    for guild in bot.guilds:
        ticket_kanali = [
            ch for ch in guild.channels
            if isinstance(ch, discord.TextChannel) and ch.name.startswith("ticket-")
        ]
        broj = len(ticket_kanali)

        await bot.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=f"{broj} aktivnih tiketa"
            )
        )


@bot.event
async def on_ready():
    print(f"Bot {bot.user} je online!")
    update_status.start()


# ----------------------------------------------------
#  KOMANDA: !aktivnitiketi
# ----------------------------------------------------
@bot.command()
async def aktivnitiketi(ctx):
    guild = ctx.guild

    ticket_kanali = [
        ch for ch in guild.channels
        if isinstance(ch, discord.TextChannel) and ch.name.startswith("ticket-")
    ]

    if not ticket_kanali:
        await ctx.send("📭 Trenutno **nema aktivnih tiketa**.")
        return

    opis = "\n".join(f"🔹 {ch.mention}" for ch in ticket_kanali)

    embed = discord.Embed(
        title="🎫 Aktivni Tiketi",
        description=f"Ukupno aktivnih tiketa: **{len(ticket_kanali)}**\n\n{opis}",
        color=0x2ecc71
    )

    await ctx.send(embed=embed)


# ----------------------------------------------------
#  KOMANDA: !stafftiket
# ----------------------------------------------------
@bot.command()
async def stafftiket(ctx):
    channel = ctx.channel

    if not channel.name.startswith("ticket-"):
        await ctx.send("❌ Ova komanda se koristi **unutar tiket kanala**.")
        return

    vidljivi = []
    for role in ctx.guild.roles:
        perms = channel.permissions_for(role)
        if perms.view_channel and not role.is_default():
            vidljivi.append(role.mention)

    embed = discord.Embed(
        title="👀 Staff koji može videti ovaj tiket",
        description="• " + "\n• ".join(vidljivi) if vidljivi else "Niko nema pristup.",
        color=0x3498db
    )

    await ctx.send(embed=embed)


# ----------------------------------------------------
#  MODERACIJA
# ----------------------------------------------------

@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    await ctx.channel.purge(limit=amount)
    await ctx.send(f"🧹 Obrisano {amount} poruka.", delete_after=3)


@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, razlog="Nema navedenog razloga."):
    await member.kick(reason=razlog)
    await ctx.send(f"👢 {member.mention} je izbačen.\n📌 Razlog: **{razlog}**")


@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, razlog="Nema navedenog razloga."):
    await member.ban(reason=razlog)
    await ctx.send(f"🔨 {member.mention} je banovan.\n📌 Razlog: **{razlog}**")


# ----------------------------------------------------
#  START BOTA (DISCORD_TOKEN iz Render-a)
# ----------------------------------------------------

TOKEN = os.getenv("DISCORD_TOKEN")

if TOKEN is None:
    print("❌ ERROR: DISCORD_TOKEN nije postavljen u Renderu!")
else:
    bot.run(TOKEN)
