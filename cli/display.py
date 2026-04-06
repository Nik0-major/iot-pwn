from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.progress import BarColumn, Progress, TextColumn

console = Console()


NEON_GREEN = "green"
NEON_BLUE = "cyan"
NEON_RED = "red"
NEON_AMBER = "yellow"
DIM = "dim"


def print_banner():
    banner = Text()
    banner.append("  ___ _____ _____   ______        ___   _ \n", style="bold cyan")
    banner.append(" |_ _|_   _|  _ \\ |  _ \\ \\      / / \\ | |\n", style="bold cyan")
    banner.append("  | |  | | | |_) || |_) \\ \\ /\\ / /|  \\| |\n", style="bold green")
    banner.append("  | |  | | |  __/ |  __/ \\ V  V / | |\\  |\n", style="bold green")
    banner.append(" |___| |_| |_|    |_|     \\_/\\_/  |_| \\_|\n", style="bold green")
    banner.append("                                          \n", style="bold green")
    banner.append("   IoT Security + PWN Learning Tracker    \n", style="bold white")

    console.print(Panel(banner, border_style="cyan", padding=(0, 2)))


def print_daily_tasks(tasks):
    table = Table(
        title="[bold cyan]>>> Today's Tasks <<<[/]",
        border_style="cyan",
        show_lines=True,
    )
    table.add_column("#", style="bold", width=3)
    table.add_column("Type", style="cyan", width=10)
    table.add_column("Task", style="white")
    table.add_column("Status", width=8, justify="center")

    for i, task in enumerate(tasks, 1):
        status = "[green]DONE[/]" if task.completed else "[yellow]TODO[/]"
        type_colors = {
            "study": "[blue]Study[/]",
            "practice": "[red]Practice[/]",
            "tool_exploration": "[magenta]Tool[/]",
        }
        task_type = type_colors.get(task.task_type, task.task_type)
        table.add_row(str(i), task_type, task.title, status)

    console.print(table)


def print_streak(streak_info):
    current = streak_info["current_streak"]
    longest = streak_info["longest_streak"]
    total = streak_info["total_checkins"]

    fire = ">" * min(current, 30)
    streak_text = Text()
    streak_text.append(f"\n  Current Streak: ", style="bold")
    streak_text.append(f"{current} days ", style="bold green")
    streak_text.append(fire, style="bold red")
    streak_text.append(f"\n  Longest Streak: ", style="bold")
    streak_text.append(f"{longest} days", style="bold cyan")
    streak_text.append(f"\n  Total Check-ins: ", style="bold")
    streak_text.append(f"{total}", style="bold white")

    console.print(Panel(streak_text, title="[bold green]Streak[/]", border_style="green"))


def print_stats(stats):
    table = Table(title="[bold cyan]Learning Progress[/]", border_style="cyan")
    table.add_column("Metric", style="bold")
    table.add_column("Value", style="green", justify="right")

    table.add_row("Current Streak", f"{stats['current_streak']} days")
    table.add_row("Longest Streak", f"{stats['longest_streak']} days")
    table.add_row("Total Check-ins", str(stats['total_checkins']))
    table.add_row("Knowledge Points", f"{stats['completed_points']}/{stats['total_points']}")
    table.add_row("Practice Tasks", f"{stats['solved_tasks']}/{stats['total_tasks']}")
    table.add_row("Badges", f"{stats['badges_earned']}/{stats['total_badges']}")

    console.print(table)

    # 进度条
    if stats['total_points'] > 0:
        pct = stats['completed_points'] / stats['total_points']
        console.print(f"\n  [bold]Overall Progress:[/]")
        with Progress(
            TextColumn("[bold cyan]{task.description}"),
            BarColumn(bar_width=40, complete_style="green", finished_style="green"),
            TextColumn("[green]{task.percentage:>3.0f}%"),
            console=console,
        ) as progress:
            task = progress.add_task("Learning", total=100)
            progress.update(task, completed=pct * 100)


def print_paths(paths_data):
    for path in paths_data:
        pct = path.get("completion_percent", 0)
        completed = path.get("completed_points", 0)
        total = path.get("total_points", 0)

        console.print(f"\n  {path.get('icon', '')} [bold cyan]{path['name']}[/]")
        console.print(f"    {path.get('description', '')[:80]}")
        console.print(f"    Progress: [green]{completed}[/]/{total} points ({pct:.1f}%)")

        bar_len = 30
        filled = int(bar_len * pct / 100)
        bar = "[green]" + "=" * filled + "[/][dim]" + "-" * (bar_len - filled) + "[/]"
        console.print(f"    [{bar}]")


def print_badges(badges):
    table = Table(title="[bold cyan]Badges[/]", border_style="cyan")
    table.add_column("Badge", style="bold")
    table.add_column("Description", style="white")
    table.add_column("Status", width=10, justify="center")

    for badge in badges:
        icon = badge.get("icon", "")
        name = badge.get("name", "")
        desc = badge.get("description", "")
        earned = badge.get("earned", False)
        status = "[green]Earned[/]" if earned else "[dim]Locked[/]"
        table.add_row(f"{icon} {name}", desc, status)

    console.print(table)


def print_tools(tools):
    table = Table(title="[bold cyan]Security Tools[/]", border_style="cyan", show_lines=True)
    table.add_column("Tool", style="bold green", width=14)
    table.add_column("Category", style="cyan", width=18)
    table.add_column("Description", style="white")

    for tool in tools:
        table.add_row(tool.name, tool.category, tool.description[:60])

    console.print(table)


def print_success(msg):
    console.print(f"  [bold green][+][/] {msg}")


def print_error(msg):
    console.print(f"  [bold red][-][/] {msg}")


def print_info(msg):
    console.print(f"  [bold cyan][*][/] {msg}")


def print_new_badges(badges):
    if badges:
        console.print("\n  [bold yellow]>>> New Badges Earned! <<<[/]")
        for badge in badges:
            console.print(f"    {badge.icon} [bold]{badge.name}[/] - {badge.description}")
