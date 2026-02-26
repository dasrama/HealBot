import discord
import asyncio
from discord import Embed
from discord.ext import commands
from discord.ext.commands import Context

from service.ai_engine import get_medical_response
from utils.sanitise import contains_markdown_code
from auth.store import get_user_tokens
from service.rate_limit import check_and_increment_user, check_and_increment_guild
from config.settings import Settings

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


async def _ensure_authorized_and_rate_limited(ctx: Context) -> bool:
    """Return True if the user is authorized and within rate limits.

    If not authorized, sends a short message with a login link.
    If rate limited, sends a polite rate-limit message.
    """
    s = Settings()
    user_id = str(ctx.author.id)

    # Authorization: require an OAuth entry for the Discord user
    tokens = get_user_tokens(user_id)
    if not tokens:
        base = s.APP_BASE_URL or "http://localhost:8000"
        login_url = f"{base.rstrip('/')}/login"
        await ctx.send(f"Please authenticate before using the bot. Log in here: {login_url}")
        return False

    # Rate limiting (user)
    user_allowed, user_remaining = check_and_increment_user(user_id, s.RATE_LIMIT_USER_PER_MIN, 60)
    if not user_allowed:
        await ctx.send("You're sending requests too quickly. Please wait a bit and try again.")
        return False

    # Rate limiting (guild) if applicable
    if ctx.guild:
        guild_id = str(ctx.guild.id)
        guild_allowed, guild_remaining = check_and_increment_guild(guild_id, s.RATE_LIMIT_GUILD_PER_MIN, 60)
        if not guild_allowed:
            await ctx.send("This server is sending too many requests. Try again later.")
            return False

    return True


@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")


@bot.command()
async def hello(ctx: Context):
    await ctx.send(f"hello {ctx.author.display_name} !!")    


@bot.command()
async def ask(ctx: Context, *, question):
    if not await _ensure_authorized_and_rate_limited(ctx):
        return
    if contains_markdown_code(question):
        await ctx.send("Please do not include markdown or code blocks in your input.")
        return
    try:
        async with ctx.typing():    
            response = await asyncio.to_thread(get_medical_response, question)
        await ctx.send(response)
    except Exception as e:
        await ctx.send("Sorry, something went wrong while processing your request.")


@bot.command()
async def symptoms(ctx: Context, *, symptom):
    if not await _ensure_authorized_and_rate_limited(ctx):
        return
    if contains_markdown_code(symptom):
        await ctx.send("Please do not include markdown or code blocks in your input.")
        return
    try:  
        async with ctx.typing():  
            question = f"What are the possible causes of {symptom}?"
            response = await asyncio.to_thread(get_medical_response, question)
        await ctx.send(response)
    except Exception as e:
        await ctx.send("Sorry, something went wrong while processing your request")
        print(str(e))


@bot.command()
async def disease(ctx: Context, *, disease_name):
    if not await _ensure_authorized_and_rate_limited(ctx):
        return
    if contains_markdown_code(disease_name):
        await ctx.send("Please do not include markdown or code blocks in your input.")
        return
    try:
        async with ctx.typing():  
            question = f"Give me detailed information about {disease_name}."
            response = await asyncio.to_thread(get_medical_response, question)
        await ctx.send(response)
    except Exception as e:
        await ctx.send("Sorry, something went wrong while processing your request")


@bot.command()
async def firstaid(ctx: Context, *, condition):
    if not await _ensure_authorized_and_rate_limited(ctx):
        return
    if contains_markdown_code(condition):
        await ctx.send("Please do not include markdown or code blocks in your input.")
        return
    try:
        async with ctx.typing():  
            question = f"What are the first aid steps for {condition}?"
            response = await asyncio.to_thread(get_medical_response, question)
        await ctx.send(response)
    except Exception as e:
        await ctx.send("Sorry, something went wrong while processing your request")    


@bot.command()
async def info(ctx: Context):
    embed = Embed(title="Available Commands", color=0x1abc9c)
    embed.add_field(name="!ask [question]", value="Ask a medical question", inline=False)
    embed.add_field(name="!symptoms [symptom]", value="Get possible causes", inline=False)
    embed.add_field(name="!disease [disease_name]", value="Learn about diseases", inline=False)
    embed.add_field(name="!firstaid [condition]", value="Get first aid tips", inline=False)
    embed.add_field(name="!info", value="Show this message", inline=False)

    await ctx.send(embed=embed)
