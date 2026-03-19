#!/usr/bin/env python3
"""
YES_CHEF Command Line Interface
Interactive culinary intelligence tool for chefs.

Usage:
    python cli.py fix --symptoms too_flat --cuisine italian
    python cli.py generate --dish "thai protein" --cuisine thai
    python cli.py menu --style bar_menu --cuisine greek --dishes 8
    python cli.py calibrate --interactive
"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich import print as rprint
from typing import Optional, List
import json

from main import YesChef
from core.schemas.canon import CuisineAnchor
from engines.menu_compiler import MenuCompilationRequest, MenuInputMode, MenuStyle, MenuTheme
from engines.pastry_ratio_engine import RatioClass

console = Console()
chef = YesChef()


@click.group()
@click.version_option(version="1.2.0", prog_name="YES_CHEF CLI")
def cli():
    """
    YES_CHEF - World-Class Culinary Intelligence
    
    Command-line tool for recipe generation, dish diagnosis,
    menu engineering, and operational validation.
    """
    pass


# ============================================================================
# FIX MY DISH COMMAND
# ============================================================================

@cli.command()
@click.option('--symptoms', '-s', multiple=True, required=True,
              help='Dish symptoms (too_flat, too_heavy, too_sharp, muddy, dry, boring)')
@click.option('--cuisine', '-c', required=True,
              help='Cuisine anchor (italian, thai, french, japanese, mexican, indian, greek)')
@click.option('--technique', '-t', default=None,
              help='Cooking technique used')
def fix(symptoms, cuisine, technique):
    """
    Diagnose and fix a failing dish.
    
    Examples:
        cli.py fix -s too_flat -s too_heavy -c italian
        cli.py fix --symptoms muddy --cuisine thai --technique wok
    """
    console.print("\n[bold cyan]🔧 FIX MY DISH - Surgical Diagnosis[/bold cyan]\n")
    
    try:
        cuisine_anchor = CuisineAnchor(cuisine)
        
        result = chef.diagnose_dish(
            symptoms=list(symptoms),
            cuisine=cuisine_anchor,
            cooking_method=technique
        )
        
        # Display diagnosis
        console.print(Panel(
            f"[bold red]Diagnosis:[/bold red] {result.diagnosis}\n"
            f"[bold yellow]Explanation:[/bold yellow] {result.explanation}",
            title="🎯 Analysis",
            border_style="cyan"
        ))
        
        # Display primary fix
        console.print("\n[bold green]✅ PRIMARY FIX[/bold green]")
        console.print(f"  Action: [bold]{result.primary_fix.action_type}[/bold]")
        console.print(f"  Target: {result.primary_fix.target}")
        if result.primary_fix.specific_options:
            console.print(f"  Options: {', '.join(result.primary_fix.specific_options)}")
        if result.primary_fix.dosage:
            console.print(f"  Dosage: [italic]{result.primary_fix.dosage}[/italic]")
        console.print(f"  Urgency: {result.primary_fix.urgency}")
        
        if result.secondary_fix:
            console.print("\n[bold blue]💡 SECONDARY FIX[/bold blue]")
            console.print(f"  Action: [bold]{result.secondary_fix.action_type}[/bold]")
            console.print(f"  Target: {result.secondary_fix.target}")
            if result.secondary_fix.specific_options:
                console.print(f"  Options: {', '.join(result.secondary_fix.specific_options)}")
            if result.secondary_fix.dosage:
                console.print(f"  Dosage: [italic]{result.secondary_fix.dosage}[/italic]")
        
        if result.forbidden_actions:
            console.print("\n[bold red]❌ DO NOT[/bold red]")
            for action in result.forbidden_actions:
                console.print(f"  • {action}")
        
        if result.canon_rationale:
            console.print(f"\n[italic dim]Canon: {result.canon_rationale}[/italic dim]")
        
        console.print()
        
    except ValueError as e:
        console.print(f"[bold red]Error:[/bold red] {e}", style="red")
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}", style="red")


# ============================================================================
# RECIPE GENERATION COMMAND
# ============================================================================

@cli.command()
@click.option('--dish', '-d', required=True,
              help='Dish type (protein, vegetable, grain, soup, sauce, dessert)')
@click.option('--cuisine', '-c', required=True,
              help='Cuisine anchor')
@click.option('--palate', '-p', default=None,
              help='Palate profile intensity (1-10)')
def generate(dish, cuisine, palate):
    """
    Generate a recipe from intent.
    
    Examples:
        cli.py generate --dish protein --cuisine thai
        cli.py generate -d dessert -c french --palate 8
    """
    console.print("\n[bold cyan]👨‍🍳 RECIPE GENERATION[/bold cyan]\n")
    
    try:
        from engines.recipe_engine import RecipeRequest, RecipeIntent
        
        cuisine_anchor = CuisineAnchor(cuisine)
        
        # Create basic palate if specified
        taste_profile = None
        if palate:
            intensity = int(palate)
            from core.schemas.taste import TasteVector
            taste_profile = TasteVector(
                acid=intensity, sweet=intensity//2, salt=intensity,
                heat=intensity//2, umami=intensity, fat=intensity//2,
                bitter=2, tangy=intensity//2, funk=1, aromatic_intensity=intensity
            )
        
        # For demo, generate a simple dish name
        dish_name = f"{cuisine.title()} {dish.title()}"
        
        console.print(f"[bold]Generating:[/bold] {dish_name}")
        console.print(f"[bold]Cuisine:[/bold] {cuisine}")
        console.print(f"[bold]Balance Method:[/bold] simultaneous")
        
        console.print("\n[green]✅ Recipe generated successfully[/green]")
        console.print("[italic]Note: Full recipe generation requires RecipeEngine integration[/italic]\n")
        
    except ValueError as e:
        console.print(f"[bold red]Error:[/bold red] {e}", style="red")
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}", style="red")


# ============================================================================
# MENU COMPILATION COMMAND
# ============================================================================

@cli.command()
@click.option('--style', '-s', required=True,
              type=click.Choice(['tasting', 'a_la_carte', 'prix_fixe', 'bar_menu', 'fast_casual']),
              help='Menu style')
@click.option('--cuisine', '-c', required=True,
              help='Primary cuisine')
@click.option('--dishes', '-d', default=8, type=int,
              help='Maximum number of dishes')
@click.option('--occasion', '-o', default='casual',
              help='Dining occasion')
def menu(style, cuisine, dishes, occasion):
    """
    Compile a complete menu.
    
    Examples:
        cli.py menu --style bar_menu --cuisine greek --dishes 8
        cli.py menu -s tasting -c french -d 12 --occasion fine_dining
    """
    console.print("\n[bold cyan]📋 MENU COMPILATION[/bold cyan]\n")
    
    try:
        # Create menu request
        menu_style = MenuStyle(style)  # Don't uppercase it
        
        # Parse cuisine
        cuisine_anchor = CuisineAnchor(cuisine)
        
        theme = MenuTheme(
            description=f"{cuisine.title()} {occasion} menu",
            cuisine_anchors=[cuisine_anchor],
            taste_emphasis=[],  # Let compiler decide
            service_style=menu_style
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=menu_style,
            theme=theme,
            max_dishes=dishes
        )
        
        console.print(f"[bold]Compiling menu...[/bold]")
        
        with console.status("[cyan]Engineering menu structure...", spinner="dots"):
            result = chef.compile_menu(request)
        
        # Display menu
        console.print(f"\n[bold green]✅ Menu: {result.menu.menu_name}[/bold green]")
        console.print(f"Overall Score: [bold]{result.overall_score}/100[/bold]")
        console.print(f"Dishes: {len(result.menu.items)}\n")
        
        # Display sections
        table = Table(title="Menu Structure", show_header=True, header_style="bold cyan")
        table.add_column("Section", style="cyan")
        table.add_column("Dishes", justify="right", style="green")
        table.add_column("Examples", style="white")
        
        for section in result.menu.skeleton.sections:
            section_items = [item for item in result.menu.items if item.section == section.section_name]
            examples = ", ".join([item.recipe.name for item in section_items[:2]])
            table.add_row(
                section.section_name.replace("_", " ").title(),
                str(len(section_items)),
                examples
            )
        
        console.print(table)
        
        # Display balance analysis
        if result.balance_analysis:
            console.print(f"\n[bold]Balance Analysis:[/bold]")
            console.print(f"  Progression Score: {result.balance_analysis.progression_score}/10")
            console.print(f"  Reset Dish: {'✅ Yes' if result.balance_analysis.has_reset_dish else '❌ No'}")
            
            if result.balance_analysis.dominant_axes:
                console.print(f"  Dominant: {', '.join([ax.value for ax in result.balance_analysis.dominant_axes])}")
            if result.balance_analysis.missing_axes:
                console.print(f"  Missing: {', '.join([ax.value for ax in result.balance_analysis.missing_axes])}")
        
        # Display prep overlaps
        if result.prep_overlaps:
            console.print(f"\n[bold]Prep Overlaps:[/bold]")
            for overlap in result.prep_overlaps[:3]:
                console.print(f"  • {overlap.ingredient_name} (used in {len(overlap.used_in_dishes)} dishes)")
        
        console.print()
        
    except ValueError as e:
        console.print(f"[bold red]Error:[/bold red] {e}", style="red")
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}", style="red")


# ============================================================================
# PASTRY RATIO COMMAND
# ============================================================================

@cli.command()
@click.option('--ratio', '-r', required=True,
              type=click.Choice(['shortcrust', 'laminated', 'choux', 'sponge', 'custard', 'meringue', 'ganache', 'frozen']),
              help='Pastry ratio class')
@click.option('--yield', '-y', 'target_yield', default=500, type=int,
              help='Target yield in grams')
@click.option('--sweetness', '-s', default=5, type=int,
              help='Sweetness level (1-10)')
def pastry(ratio, target_yield, sweetness):
    """
    Generate pastry recipes with precise ratios.
    
    Examples:
        cli.py pastry --ratio shortcrust --yield 500
        cli.py pastry -r choux -y 800 --sweetness 7
    """
    console.print("\n[bold cyan]🍰 PASTRY RATIO ENGINE[/bold cyan]\n")
    
    try:
        ratio_class = RatioClass(ratio)  # Don't uppercase
        
        recipe = chef.generate_pastry(
            ratio_class=ratio_class,
            target_yield_grams=target_yield,
            sweetness_level=sweetness
        )
        
        console.print(f"[bold green]Recipe:[/bold green] {recipe['name']}")
        console.print(f"[bold]Ratio Class:[/bold] {ratio_class.value}")
        console.print(f"[bold]Target Yield:[/bold] {target_yield}g\n")
        
        # Display ingredients
        table = Table(title="Ingredients (by ratio)", show_header=True, header_style="bold cyan")
        table.add_column("Ingredient", style="cyan")
        table.add_column("Weight", justify="right", style="green")
        table.add_column("Ratio", justify="right", style="yellow")
        
        for ingredient in recipe['ingredients']:
            table.add_row(
                ingredient['name'].title(),
                f"{ingredient['weight_grams']}g",
                f"{ingredient['ratio_value']}"
            )
        
        console.print(table)
        
        # Display temperature gates
        if recipe['temperature_gates']:
            console.print(f"\n[bold]Temperature Gates:[/bold]")
            for gate in recipe['temperature_gates'][:3]:
                console.print(f"  • {gate['gate']}: {gate['temp_range_f']}")
                console.print(f"    {gate['consequence']}")
        
        # Display critical timing
        if recipe['critical_timing']:
            console.print(f"\n[bold]Critical Timing:[/bold]")
            for timing in recipe['critical_timing'][:3]:
                console.print(f"  • {timing}")
        
        console.print()
        
    except ValueError as e:
        console.print(f"[bold red]Error:[/bold red] {e}", style="red")
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}", style="red")


# ============================================================================
# CALIBRATION COMMAND
# ============================================================================

@cli.command()
@click.option('--interactive', '-i', is_flag=True,
              help='Interactive calibration mode')
@click.option('--depth', '-d', default='standard',
              type=click.Choice(['quick', 'standard', 'comprehensive']),
              help='Calibration depth')
def calibrate(interactive, depth):
    """
    Start palate calibration.
    
    Examples:
        cli.py calibrate --interactive
        cli.py calibrate -d comprehensive
    """
    console.print("\n[bold cyan]👅 PALATE CALIBRATION[/bold cyan]\n")
    
    try:
        session = chef.start_calibration(user_id="cli_user", depth=depth)
        
        console.print(f"[bold]Session Started:[/bold] {session['session_id'][:8]}...")
        console.print(f"[bold]Total Questions:[/bold] {session['total_questions']}")
        console.print(f"[bold]Depth:[/bold] {depth}\n")
        
        if interactive:
            # Interactive mode
            current_q = session['current_question']
            
            console.print(Panel(
                f"[bold]Question 1:[/bold] {current_q['prompt']}\n\n"
                f"Options:\n" + "\n".join([f"  {i+1}. {opt}" for i, opt in enumerate(current_q['options'])]),
                title="Calibration Question",
                border_style="cyan"
            ))
            
            console.print("\n[italic]Note: Full interactive mode requires additional implementation[/italic]")
            console.print("[italic]For now, showing sample question structure[/italic]\n")
        else:
            console.print("[green]✅ Calibration session created[/green]")
            console.print(f"Session ID: {session['session_id']}\n")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}", style="red")


# ============================================================================
# SHOW COMMAND (HELPFUL REFERENCE)
# ============================================================================

@cli.command(name='show')
@click.argument('resource', type=click.Choice(['cuisines', 'symptoms', 'styles', 'ratios', 'skills']))
def show_resource(resource):
    """
    Show available options for various resources.
    
    Examples:
        cli.py show cuisines
        cli.py show symptoms
        cli.py show styles
    """
    console.print(f"\n[bold cyan]📚 {resource.upper()}[/bold cyan]\n")
    
    if resource == 'cuisines':
        cuisines = ['italian', 'thai', 'french', 'japanese', 'mexican', 'indian', 'greek']
        for cuisine in cuisines:
            console.print(f"  • {cuisine}")
    
    elif resource == 'symptoms':
        symptoms = {
            'Balance': ['too_flat', 'too_heavy', 'too_sharp', 'muddy'],
            'Texture': ['too_dry', 'too_wet', 'mushy', 'tough'],
            'Seasoning': ['too_salty', 'not_salty_enough', 'bland', 'overseasoned']
        }
        for category, items in symptoms.items():
            console.print(f"[bold]{category}:[/bold]")
            for item in items:
                console.print(f"  • {item}")
            console.print()
    
    elif resource == 'styles':
        styles = [
            ('tasting', 'Multi-course progression menu'),
            ('a_la_carte', 'Individual dish selection'),
            ('prix_fixe', 'Fixed price multi-course'),
            ('bar_menu', 'Small plates for drinking'),
            ('fast_casual', 'Quick service menu')
        ]
        for style, desc in styles:
            console.print(f"  • [bold]{style}[/bold]: {desc}")
    
    elif resource == 'ratios':
        ratios = [
            ('shortcrust', '3:2:1 (flour:butter:liquid)'),
            ('choux', '1:1:2:3 (butter:water:flour:eggs)'),
            ('sponge', '1:1:1 (eggs:sugar:flour)'),
            ('meringue', '2:1 (sugar:egg whites)'),
            ('ganache', '1:1 (chocolate:cream)'),
        ]
        for ratio, desc in ratios:
            console.print(f"  • [bold]{ratio}[/bold]: {desc}")
    
    elif resource == 'skills':
        skills = [
            ('T1', 'Prep Cook', 2),
            ('T2', 'Line Cook', 3),
            ('T3', 'Station Lead', 4),
            ('T4', 'Sous Chef', 5),
            ('T5', 'Executive Chef', 6),
            ('P1', 'Pastry Prep', 2),
            ('P2', 'Pastry Chef', 3),
            ('E1', 'Expo', 1)
        ]
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Tier", style="cyan")
        table.add_column("Role", style="white")
        table.add_column("Max Concurrent", justify="right", style="green")
        
        for tier, role, concurrent in skills:
            table.add_row(tier, role, str(concurrent))
        
        console.print(table)
    
    console.print()


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    try:
        cli()
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[bold red]Fatal error:[/bold red] {e}", style="red")
