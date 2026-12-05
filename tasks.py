import discord
from discord.ext import commands
import json
import os 
from datetime import datetime
from dotenv import load_dotenv
import random


#List of Gifs for !done command
DONE_GIFS = [
   "https://media0.giphy.com/media/v1.Y2lkPTc5MGI3NjExOTIwMW4ybXJ4amF3cGp3MWEzNDN6eGNoZ3dxNnV6OTBiYjMzbTBpMiZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/l0Iyl55kTeh71nTXy/giphy.gif"
   "https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjExaGV3ZmhkMDhib243eDBvOXIyMjJ0NXFzbjQ1emp0czBxMnRnYnRyNCZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/DC88BTLaGyD6bgtAyw/giphy.gif"
   "https://media3.giphy.com/media/v1.Y2lkPTc5MGI3NjExamNlMnp4d3FsZnhpN2VnaGdwY2NvcTkxemF6ZjQ1OHl4bmxzeHZxNyZlcD12MV9naWZzX3NlYXJjaCZjdD1n/TG080vRGwrNBHPfKo4/200.webp"
   "https://media2.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3aGIyZGFsY3B6Zm50dWZkcWw0M3I0ZjN5Mm1iZWZwMnM3YmVuMngyZSZlcD12MV9naWZzX3JlbGF0ZWQmY3Q9Zw/4OKiERTwYyAHEjDMns/giphy.webp"
]

ADD_GIFS = [
    "https://media0.giphy.com/media/v1.Y2lkPTc5MGI3NjExcnhrcGlyY2xhdWEwbWQ1MDN6bmJmM3U4NDR3cjR6YnZmaXg5dHJtYiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/R84bEx7etWPDFafKhm/200.webp"
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExYnpnNGt3N3Z1anhocW84ZW83aHBvbjJ1ZXpmamlrdWMyYjVjM3hxNSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/R0nn6JhamSFd2LlP6B/giphy.gif"
]


#load enviroment variable
load_dotenv()


Token = os.getenv("DISCORD_TOKEN")

#Setup
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

#JSON File location
FILE = "tasks.json"

#load tasks from JSON
def load_tasks():
    if os.path.exists(FILE):
         with open(FILE, "r") as file:
            return json.load(file)

    return{}

#Save to JSON
def save_tasks():
    with open(FILE, "w") as file:
        json.dump(tasks, file, indent=4)

#load already existing tasks on bot startup
tasks = load_tasks()

#bot startup message
@bot.event
async def on_ready():
    print(f"Bot is online as {bot.user}")

if Token is None:
    raise SystemExit("DISCORD_TOKEN not found. check .env")

# Add task command
@bot.command(name="addtask")
async def add_task(ctx, assignee: discord.Member, due_date: str, *, description: str):

#Check date format
    try:
        datetime.strptime(due_date, "%Y-%m-%d")
    except ValueError:
        await ctx.send("Invalid date. Use YYYY-MM-DD.")
        return

    #produce task ID
    if tasks:
        task_id = str(max(int(key) for key in tasks) + 1)
    else:
        task_id = "1"
        

    # Create Task
    tasks[task_id] = {
        "description": description,
        "assignee": str(assignee.id),
        "due_date": due_date,
        "completed": False
    }

    #Save tasks to JSON
    save_tasks()

    await ctx.send(
        f"Task #{task_id} created!\n"
        f"Description: {description}\n"
        f"Assigned to: {assignee.mention}\n"
        f"Due date: {due_date}"
    )
    await ctx.send(random.choice(ADD_GIFS))

#List and filter Tasks Command
@bot.command(name="tasks_list")
async def list_tasks(ctx, assignee: discord.Member = None):

    found = False

    for task_id, task in tasks.items():

        #Skip tasks that are completed 
        if task["completed"]:
            continue

        #Filter by assigned person if provided
        if assignee and task ["assignee"] != str(assignee.id):
            continue

        await ctx.send(
            f"**Task # {task_id}**\n"
            f"Description: {task['description']}\n"
            f"Assigned to: <@{task['assignee']}>\n"
            f"Due date: {task['due_date']}"
        )

        found = True

        if not found:
            await ctx.send("No tasks Found")


#Complete Task
@bot.command(name="done")
async def complete_task(ctx, task_id: str):

# Check if task exists
    if task_id not in tasks:
     await ctx.send("Task ID does not exist.")
     return

#Check if task is completed
    if tasks[task_id]["completed"]:
     await ctx.send("This task has already been completed.")
     return


    #mark task as completed

    tasks[task_id]["completed"] = True

#Save changes
    save_tasks

    await ctx.send(f"Task #{task_id} is now marked as completed!")
    await ctx.send(random.choice(DONE_GIFS))
    
# Meeting and help commands

@bot.command()
async def meeting(ctx, *, title="Team Meeting"):
    notes = (
        f"**Meeting Notes: {title}**\n"
        "**Date:** \n"
        "**Attendees:** \n"
        "**Topics Discussed:** \n"
        "**Decisions Made:** \n"
        "**Next Meeting Time:** "
    )
    await ctx.send(notes)


@bot.command()
async def help(ctx):
    msg = (
        "**Available Commands:**\n"
        "`!meeting` - Posts a template for meeting notes\n"
        "`!addtask @user YYYY-MM-DD description` - Add a new task\n"
        "`!tasks_list` - Show open tasks (or add `@user` to filter)\n"
        "`!done id` - Mark a task as completed\n"
        "`!help` - Shows this list of commands"
    )
    await ctx.send(msg)
bot.run(Token)
