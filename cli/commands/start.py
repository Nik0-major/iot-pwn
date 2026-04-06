import click

from cli.db import init_db, get_session
from cli.display import print_banner, print_success, print_info
from server.services.seed import run_all_seeds


@click.command()
def start():
    """Initialize the database and seed data."""
    print_banner()
    print_info("Initializing database...")

    init_db()
    print_success("Database created")

    print_info("Loading seed data...")
    session = get_session()
    try:
        run_all_seeds(session)
        print_success("Seed data loaded")
    finally:
        session.close()

    print_success("IoT-PWN Learning Tracker is ready!")
    print_info("Run 'iot-pwn today' to see today's tasks")
    print_info("Run 'iot-pwn checkin' to record a check-in")
    print_info("Run 'iot-pwn stats' to view your progress")
