import click

from cli.commands.start import start
from cli.commands.today import today
from cli.commands.checkin_cmd import checkin
from cli.commands.stats_cmd import stats
from cli.commands.paths_cmd import paths
from cli.commands.practice_cmd import practice
from cli.commands.tools_cmd import tools


@click.group()
@click.version_option(version="1.0.0", prog_name="iot-pwn")
def cli():
    """IoT Security + PWN Learning Tracker - CLI"""
    pass


cli.add_command(start)
cli.add_command(today)
cli.add_command(checkin)
cli.add_command(stats)
cli.add_command(paths)
cli.add_command(practice)
cli.add_command(tools)


if __name__ == "__main__":
    cli()
