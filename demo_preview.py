import time
import sys
import random
from rich.console import Console
from rich.panel import Panel
from rich.layout import Layout
from rich.table import Table
from rich.align import Align
from rich.text import Text
from rich import box
from rich.prompt import Prompt
from rich.live import Live
from rich.spinner import Spinner
from rich.columns import Columns

# Initialize Rich Console
console = Console()

def display_header():
    """Displays the stylized header banner."""
    header_text = Text("⚡ LeadEnricher AI Engine v1.0 [BETA]", style="bold bright_cyan justify-center")
    header_panel = Panel(
        Align.center(header_text, vertical="middle"),
        box=box.DOUBLE,
        border_style="magenta",
        padding=(1, 2)
    )
    console.print(header_panel)
    console.print()

def simulate_loading():
    """Simulates the extraction process with live spinners."""
    stages = [
        ("🌐 Fetching raw DOM structure from target site...", 1.5),
        ("🧹 Stripping CSS/JS clutter & tokenizing page content...", 2.0),
        ("🧠 Running Groq Llama-3.3-70B semantic extraction...", 3.0)
    ]
    
    for stage_text, duration in stages:
        with Live(Spinner("dots", text=Text(stage_text, style="cyan")), refresh_per_second=10, transient=True) as live:
            time.sleep(duration)
        console.print(f"[bold bright_green]✓[/bold bright_green] {stage_text}")
    console.print()

def generate_layout(domain):
    """Generates the multi-panel Rich layout with mock data."""
    
    # Mock data based on domain (defaulting to stripe-like data if unknown)
    is_stripe = "stripe" in domain.lower()
    
    company_name = "Stripe" if is_stripe else domain.split('.')[0].capitalize()
    target_aud = "Developers & E-commerce businesses" if is_stripe else "B2B SaaS / Enterprise"
    val_prop = "Financial infrastructure for the internet" if is_stripe else "AI-driven automation platform"
    
    pricing = "2.9% + 30¢ per charge" if is_stripe else "Usage-based / SaaS Tier"
    tech_stack = "React, Node.js, Stripe API" if is_stripe else "Next.js, Python, AWS"
    decision_maker = "Head of Payments / CTO" if is_stripe else "VP of Sales / RevOps"
    
    # Panel 1: Target Overview
    overview_text = Text()
    overview_text.append(f"Domain:      ", style="slate_blue1")
    overview_text.append(f"{domain}\n", style="bright_white bold")
    overview_text.append(f"Status Code: ", style="slate_blue1")
    overview_text.append(f"200 OK\n", style="bright_green")
    overview_text.append(f"Latency:     ", style="slate_blue1")
    overview_text.append(f"{random.randint(120, 350)}ms\n", style="yellow")
    overview_text.append(f"Title:       ", style="slate_blue1")
    overview_text.append(f"{company_name} | {val_prop}", style="bright_white italic")
    
    panel_overview = Panel(
        overview_text,
        title="[bold cyan]Target Overview[/bold cyan]",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2)
    )

    # Panel 2: Core Business Insights
    insights_text = Text()
    insights_text.append(f"Company:  ", style="slate_blue1")
    insights_text.append(f"{company_name}\n\n", style="bright_white bold")
    insights_text.append(f"Value:    ", style="slate_blue1")
    insights_text.append(f"{val_prop}\n\n", style="bright_white")
    insights_text.append(f"Audience: ", style="slate_blue1")
    insights_text.append(f"{target_aud}", style="bright_magenta")
    
    panel_insights = Panel(
        insights_text,
        title="[bold magenta]Core Business Insights[/bold magenta]",
        border_style="magenta",
        box=box.ROUNDED,
        padding=(1, 2)
    )

    # Panel 3: Sales Intelligence Table
    table = Table(show_header=True, header_style="bold bright_cyan", box=box.SIMPLE_HEAD)
    table.add_column("Metric", style="slate_blue1")
    table.add_column("Extracted Data", style="bright_white")
    table.add_column("Confidence", justify="right", style="bright_green")
    
    table.add_row("Pricing Model", pricing, f"{random.randint(92, 99)}%")
    table.add_row("Tech Stack", tech_stack, f"{random.randint(85, 95)}%")
    table.add_row("Decision Maker", decision_maker, f"{random.randint(88, 97)}%")
    
    panel_table = Panel(
        table,
        title="[bold bright_green]Sales Intelligence[/bold bright_green]",
        border_style="bright_green",
        box=box.ROUNDED,
        padding=(1, 2)
    )
    
    return panel_overview, panel_insights, panel_table

def stream_icebreaker(domain):
    """Simulates a typing effect for the generated icebreaker."""
    company = "Stripe" if "stripe" in domain.lower() else domain.split('.')[0].capitalize()
    
    icebreaker_text = f"Hey, noticed {company} is scaling financial infrastructure fast. I built a tool that automates prospect site research using AI—so your AEs can stop digging through HTML and start selling. Want to see a 60-second demo?"
    
    panel_title = "[bold bright_yellow]Hyper-Personalized Icebreaker Hook[/bold bright_yellow]"
    
    console.print(f" {panel_title}")
    console.print(" ╭─────────────────────────────────────────────────────────────────────────────╮", style="bright_yellow")
    
    sys.stdout.write(" │ ")
    sys.stdout.flush()
    
    for char in icebreaker_text:
        # Use neon green for text
        console.print(char, end="", style="bold bright_green")
        sys.stdout.flush()
        time.sleep(random.uniform(0.01, 0.05))
        
    print()
    console.print(" ╰─────────────────────────────────────────────────────────────────────────────╯\n", style="bright_yellow")


def main():
    console.clear()
    display_header()
    
    domain = Prompt.ask("[bold bright_white]Enter target domain[/bold bright_white]", default="stripe.com")
    console.print()
    
    simulate_loading()
    
    # Generate and display Layout
    p1, p2, p3 = generate_layout(domain)
    
    # Display in a grid using Columns
    console.print(Columns([p1, p2]))
    console.print(p3)
    console.print()
    
    stream_icebreaker(domain)
    
if __name__ == "__main__":
    main()
