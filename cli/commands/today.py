import click

from cli.db import get_session
from cli.display import print_daily_tasks, print_info
from server.services.daily_task import generate_daily_tasks


@click.command()
def today():
    """Show today's learning tasks."""
    session = get_session()
    try:
        tasks = generate_daily_tasks(session)
        if tasks:
            print_daily_tasks(tasks)
        else:
            print_info("No tasks generated for today. Run 'iot-pwn start' first.")
    finally:
        session.close()
