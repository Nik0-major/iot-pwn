import click

from sqlalchemy import select

from cli.db import get_session
from cli.display import print_tools, print_info, console
from server.models.tool import SecurityTool


@click.command(name="tools")
@click.option("--category", "-c", default=None, help="Filter by category")
@click.option("--detail", "-d", default=None, help="Show detailed tool info by name")
def tools(category, detail):
    """List security tools and their usage."""
    session = get_session()
    try:
        if detail:
            _show_tool_detail(session, detail)
        else:
            query = select(SecurityTool).order_by(SecurityTool.category, SecurityTool.name)
            if category:
                query = query.where(SecurityTool.category == category)
            all_tools = session.scalars(query).all()

            if not all_tools:
                print_info("No tools found. Run 'iot-pwn start' first.")
                return

            print_tools(all_tools)
    finally:
        session.close()


def _show_tool_detail(session, name):
    tool = session.scalar(
        select(SecurityTool).where(SecurityTool.name.ilike(f"%{name}%"))
    )
    if not tool:
        print_info(f"Tool '{name}' not found.")
        return

    console.print(f"\n  [bold green]{tool.name}[/] [{tool.category}]")
    console.print(f"  {tool.description}\n")
    console.print(f"  [bold cyan]Install:[/]")
    for line in tool.install_cmd.split("\n"):
        console.print(f"    [green]{line}[/]")
    console.print(f"\n  [bold cyan]Usage:[/]")
    for line in tool.usage_example.split("\n"):
        console.print(f"    {line}")
    if tool.documentation_url:
        console.print(f"\n  [bold cyan]Documentation:[/] {tool.documentation_url}")
