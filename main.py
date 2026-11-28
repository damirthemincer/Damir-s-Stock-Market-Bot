import discord
from discord.ext import commands, tasks
from dotenv import load_dotenv
import os
import schedule
from pathlib import Path
import json
from discord import app_commands
import random

# Load .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# Global Functions

"""
Randomizer Chances

30%: Stays the same (* 1.0)
15%: * 1.03
10%: * 0.98
10%: * 1.02
7.5%: * 1.15
7.5%: * 0.85
7.5%: * 1.1
7.5%: * 0.9
3%: * 1.2
1%: * 0.75
0.5%: * 0.40
0.5%: * 1.5
"""


def stock_rand(stock: int, risk: int):
    stock_rand_num = random.randint(0, 1000)
    # Applied Risk
    if risk == 1:
        applied_risk = 1.05
    elif risk == 2:
        applied_risk = 1.1
    elif risk == 3:
        applied_risk = 1.15
    elif risk == 4:
        applied_risk = 1.2
    elif risk == 5:
        applied_risk = 1.25
    elif risk == 6:
        applied_risk = 1.3
    elif risk == 7:
        applied_risk = 1.35
    elif risk == 8:
        applied_risk = 1.4
    elif risk == 9:
        applied_risk = 1.45
    elif risk == 10:
        applied_risk = 1.5

    # Stock Rand * applied_risk

    if 0 <= stock_rand_num <= 300:
        stock *= 1.0
        return round(stock)
    elif 301 <= stock_rand_num <= 450:
        stock *= 1.03 * applied_risk
        return round(stock)
    elif 451 <= stock_rand_num <= 550:
        stock *= 0.98 / applied_risk
        return round(stock)
    elif 551 <= stock_rand_num <= 650:
        stock *= 1.02 * applied_risk
        return round(stock)
    elif 651 <= stock_rand_num <= 725:
        stock *= 1.15 * applied_risk
        return round(stock)
    elif 726 <= stock_rand_num <= 800:
        stock *= 0.85 / applied_risk
        return round(stock)
    elif 801 <= stock_rand_num <= 875:
        stock *= 1.1 * applied_risk
        return round(stock)
    elif 876 <= stock_rand_num <= 950:
        stock *= 0.9 / applied_risk
        return round(stock)
    elif 951 <= stock_rand_num <= 980:
        stock *= 1.2 * applied_risk
        return round(stock)
    elif 981 <= stock_rand_num <= 990:
        stock *= 0.75 / applied_risk
        return round(stock)
    elif 991 <= stock_rand_num <= 995:
        stock *= 0.4 / applied_risk
        return round(stock)
    elif 996 <= stock_rand_num <= 1000:
        stock *= 1.5 * applied_risk
        return round(stock)


def has_started(user_id):
    str(user_id)
    check_path = Path(f"user_data/{user_id}.json")
    if check_path.is_file():
        return True
    else:
        return False


# Global Variables


# Intents
intents = discord.Intents.default()
intents.message_content = True

# Tasks loop


@tasks.loop(seconds=10)
async def update_stock_price():
    for file_path in Path('active_company_data/').iterdir():
        with open(f"active_company_data/{file_path.name}", "r") as file:
            data = json.load(file)
            current_price = data["current_stock"]
            risk = data["risk"]
            updated_price = stock_rand(current_price, risk=risk)
            data["current_stock"] = updated_price
            print(updated_price)
            with open(f"active_company_data/{file_path.name}", "w") as file:
                json.dump(data, file, indent=1)


@update_stock_price.before_loop
async def before_update_stock_price():
    await bot.wait_until_ready()


@tasks.loop(seconds=1)
async def every_second_task():
    print("This is a second")


@every_second_task.before_loop
async def before_every_second_task():
    await bot.wait_until_ready()

# Bot setup

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s)")
        every_second_task.start()
        print("Started every_second_task()")
        update_stock_price.start()
        print("Started update_stock_price()")
    except Exception as e:
        print(f"Sync failed: {e}")


# Prefix command

@bot.command()
async def test(ctx):
    await ctx.send("Test command works!")


@bot.command()
async def market(ctx):
    message = ""
    for file_path in Path('active_company_data/').iterdir():
        with open(f"active_company_data/{file_path.name}", "r") as file:
            data = json.load(file)
            message += f"\n{data["name"]}: {data["current_stock"]} 💰"
    await ctx.reply(message)


@bot.command()
async def company(ctx, target):
    target = target.lower()
    check_path = Path(f"active_company_data/{target}.json")
    if not check_path.is_file():
        await ctx.reply("Company does not exist, or you made a typo. Please double check your message.")
        return
    with open(f"active_company_data/{target}.json", "r") as file:
        data = json.load(file)
        message = f"Name: **{data["name"]}** \nDescription: *{data["desc"]}* \nCurrent individual share price: **{str(data["current_stock"])}** \nRisk: **{str(data["risk"])}/10** \nOutstanding Shares: **{str(data["shares"])}**"
    await ctx.reply(message)


@company.error
async def company_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply(f"You missed a required parameter: `{error.param.name}` \n-# A parameter is a missing value in your command, in this case you are missing the *{error.param.name}* parameter.")


@bot.command()
async def test_rand(ctx):
    await ctx.reply(str(stock_rand(stock=25)))


@bot.command()
async def start(ctx):
    user = ctx.author.id
    check_path = Path(f"user_data/{user}.json")
    if check_path.is_file():
        await ctx.reply("You've already started, get to investing!")
        return
    else:
        amount = 1000
        data = {
            "amount": amount,
            "shares": {}
        }
        with open(f"user_data/{user}.json", "w") as file:
            json.dump(data, file, indent=1)
        await ctx.reply("You are now ready to start investing!")


@bot.command()
async def profile(ctx):
    user = ctx.author.id
    username = ctx.author.name
    if has_started(user) == False:
        await ctx.reply("You haven't started yet, please start by using `/start`")
        return
    else:
        with open(f"user_data/{user}.json", "r") as file:
            data = json.load(file)
            message = f"User: **{username}** \nUser ID: **{user}** \nBalance: **{data["amount"]}**"
        await ctx.reply(message)


@bot.command()
async def buy(ctx, target_company, amount_buy):
    user = ctx.author.id
    target_company = str(target_company.lower())
    amount_buy = int(amount_buy)
    if amount_buy == 0:
        await ctx.reply("You bought 0 shares🤯")
        return
    if amount_buy < 0:
        await ctx.reply("Please put a value greater or equal to 1.")
        return
    check_path = Path(f"active_company_data/{target_company}.json")
    if not check_path.is_file():
        await ctx.reply("Company does not exist, or you made a typo. Please double check your message.")
        return
    if has_started(user) == False:
        await ctx.reply("You haven't started yet, please start by using `/start`")
        return
    else:
        with open(f"active_company_data/{target_company}.json", "r") as file:
            company_data = json.load(file)
            if amount_buy > company_data["shares"]:
                await ctx.reply("You cannot buy more shares than what is available.")
                return
            with open(f"user_data/{user}.json") as file:
                user_data = json.load(file)
                if amount_buy * company_data["current_stock"] > user_data["amount"]:
                    await ctx.reply("You cannot buy more than you can afford.")
                    return
                else:
                    total = amount_buy * company_data["current_stock"]
                    user_data["amount"] -= total
                    user_data["shares"][target_company] = user_data["shares"].get(
                        target_company, 0) + amount_buy
                    with open(f"user_data/{user}.json", "w") as file:
                        json.dump(user_data, file, indent=1)
                    company_data["shares"] -= amount_buy
                    company_name = company_data["name"]
                    with open(f"active_company_data/{target_company}.json", "w") as file:
                        json.dump(company_data, file, indent=1)
                    await ctx.reply(f"You have bought {str(amount_buy)} share(s) of {str(company_name)} for {str(total)}.")


@buy.error
async def buy_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply(f"You missed a required parameter: `{error.param.name}` \n-# A parameter is a missing value in your command, in this case you are missing the *{error.param.name}* parameter.")


# Slash command


@bot.tree.command(name="test", description="Test slash command")
async def slash_test(interaction: discord.Interaction):
    await interaction.response.send_message("Slash command works!")


@bot.tree.command(name="market", description="Views the current stock market!")
async def market(interaction: discord.Interaction):
    message = ""
    for file_path in Path('active_company_data/').iterdir():
        with open(f"active_company_data/{file_path.name}", "r") as file:
            data = json.load(file)
            message += f"\n{data["name"]}: {data["current_stock"]} 💰"
    await interaction.response.send_message(message)


@bot.tree.command(name="company", description="View more details about a specific company!")
@app_commands.describe(target="Put a companies name, capitalization doesn't matter.")
async def company(interaction: discord.Interaction, target: str):
    target = target.lower()
    check_path = Path(f"active_company_data/{target}.json")
    if not check_path.is_file():
        await interaction.response.send_message("Company does not exist, or you made a typo. Please double check your message.")
        return
    with open(f"active_company_data/{target}.json", "r") as file:
        data = json.load(file)
        message = f"Name: **{data["name"]}** \nDescription: *{data["desc"]}* \nCurrent individual share price: **{str(data["current_stock"])}** \nRisk: **{str(data["risk"])}/10** \nOutstanding Shares: **{str(data["shares"])}**"
    await interaction.response.send_message(message)


@bot.tree.command(name="start", description="Use this command first before starting anything")
async def start(interaction: discord.Interaction):
    user = str(interaction.user.id)
    check_path = Path(f"user_data/{user}.json")
    if check_path.is_file():
        await interaction.response.send_message(
            "You've already started, get to investing!")
        return
    else:
        amount = 1000
        data = {
            "amount": amount,
            "shares": {}
        }
        with open(f"user_data/{user}.json", "w") as file:
            json.dump(data, file, indent=1)
        await interaction.response.send_message("You are now ready to start investing!")


@bot.tree.command(name="profile", description="View your profile")
async def profile(interaction: discord.Interaction):
    user = str(interaction.user.id)
    username = str(interaction.user.name)
    if has_started(user) == False:
        await interaction.response.send_message("You haven't started yet, please start by using `/start`")
        return
    else:
        with open(f"user_data/{user}.json", "r") as file:
            data = json.load(file)
            message = f"User: **{username}** \nUser ID: **{user}** \nBalance: **{data["amount"]}**"
        await interaction.response.send_message(message)


@bot.tree.command(name="buy", description="Buy a share of a company!")
@app_commands.describe(target_company="Put a companies name, capitalization doesn't matter.")
@app_commands.describe(amount_buy="Put how many shares of a company you are planning to buy.")
async def buy(interaction: discord.Interaction, target_company: str, amount_buy: int):
    user = str(interaction.user.id)
    target_company = str(target_company.lower())
    amount_buy = int(amount_buy)
    if amount_buy == 0:
        await interaction.response.send_message("You bought 0 shares🤯")
        return
    if amount_buy < 0:
        await interaction.response.send_message("Please put a value greater or equal to 1.")
        return
    check_path = Path(f"active_company_data/{target_company}.json")
    if not check_path.is_file():
        await interaction.response.send_message("Company does not exist, or you made a typo. Please double check your message.")
        return
    if has_started(user) == False:
        await interaction.response.send_message("You haven't started yet, please start by using `/start`")
        return
    else:
        with open(f"active_company_data/{target_company}.json", "r") as file:
            company_data = json.load(file)
            if amount_buy > company_data["shares"]:
                await interaction.response.send_message("You cannot buy more shares than what is available.")
                return
            with open(f"user_data/{user}.json") as file:
                user_data = json.load(file)
                if amount_buy * company_data["current_stock"] > user_data["amount"]:
                    await interaction.response.send_message("You cannot buy more than you can afford.")
                    return
                else:
                    total = amount_buy * company_data["current_stock"]
                    user_data["amount"] -= total
                    user_data["shares"][target_company] = user_data["shares"].get(
                        target_company, 0) + amount_buy
                    with open(f"user_data/{user}.json", "w") as file:
                        json.dump(user_data, file, indent=1)
                    company_data["shares"] -= amount_buy
                    company_name = company_data["name"]
                    with open(f"active_company_data/{target_company}.json", "w") as file:
                        json.dump(company_data, file, indent=1)
                    await interaction.response.send_message(f"You have bought {str(amount_buy)} share(s) of {str(company_name)} for {str(total)}.")


# Run bot
bot.run(TOKEN)
