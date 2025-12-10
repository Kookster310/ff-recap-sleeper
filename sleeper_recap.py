#!/usr/bin/env python3
"""
Main CLI script for generating Sleeper fantasy football season recaps.
"""
import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from typing import Optional, Dict
import sys

from sleeper_api import SleeperAPI
from analyzer import LeagueAnalyzer
from recap_generator import RecapGenerator
from datetime import datetime

app = typer.Typer(help="Generate AI-powered season recaps for Sleeper fantasy football leagues")
console = Console()


@app.command()
def generate(
    league_id: str = typer.Option(..., "--league-id", "-l", help="Your Sleeper league ID"),
    season: int = typer.Option(2024, "--season", "-s", help="Season year"),
    output: str = typer.Option("recap.md", "--output", "-o", help="Output file path"),
    model: str = typer.Option("gpt-3.5-turbo", "--model", "-m", help="OpenAI model to use"),
    no_ai: bool = typer.Option(False, "--no-ai", help="Generate data analysis only, without AI narrative"),
):
    """
    Generate a comprehensive season recap for your Sleeper league.
    
    Example:
        python sleeper_recap.py --league-id 123456789 --season 2024
    """
    console.print(Panel.fit(
        f"[bold blue]Sleeper Season Recap Generator[/bold blue]\n"
        f"League ID: {league_id}\n"
        f"Season: {season}",
        title="Starting"
    ))
    
    api = SleeperAPI()
    
    # Fetch league data
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task1 = progress.add_task("Fetching league data...", total=None)
        league_data = api.get_league(league_id)
        if not league_data:
            console.print("[red]Error: Could not fetch league data. Check your league ID.[/red]")
            sys.exit(1)
        
        progress.update(task1, description="Fetching users...")
        users = api.get_league_users(league_id)
        if not users:
            console.print("[red]Error: Could not fetch league users.[/red]")
            sys.exit(1)
        
        progress.update(task1, description="Fetching rosters...")
        rosters = api.get_league_rosters(league_id)
        if not rosters:
            console.print("[red]Error: Could not fetch league rosters.[/red]")
            sys.exit(1)
        
        progress.update(task1, description="Fetching matchups...")
        matchups = api.get_all_matchups(league_id, season)
        if not matchups:
            console.print("[yellow]Warning: No matchups found for this season.[/yellow]")
            matchups = {}
        
        progress.update(task1, description="Fetching transactions...")
        transactions = api.get_season_transactions(league_id, season)
        
        progress.update(task1, description="Fetching player data...")
        all_players = api.get_all_players()
        player_lookup = {}
        if all_players:
            # Create lookup: player_id -> "First Last"
            for player_id, player_info in all_players.items():
                first_name = player_info.get("first_name", "")
                last_name = player_info.get("last_name", "")
                if first_name and last_name:
                    player_lookup[str(player_id)] = f"{first_name} {last_name}"
                elif first_name:
                    player_lookup[str(player_id)] = first_name
                elif last_name:
                    player_lookup[str(player_id)] = last_name
        else:
            console.print("[yellow]Warning: Could not fetch player data. Player IDs will be used instead.[/yellow]")
        
        progress.update(task1, description="Analyzing data...")
        analyzer = LeagueAnalyzer(league_data, users, rosters, matchups, transactions)
        analysis = analyzer.generate_all_analysis()
        
        progress.update(task1, description="Analysis complete!")
    
    # Display summary
    console.print("\n[green]✓[/green] Data fetched and analyzed successfully!")
    console.print(f"  - League: {analysis['league_info']['name']}")
    console.print(f"  - Teams: {analysis['league_info']['total_teams']}")
    console.print(f"  - Matchups: {len(analysis['matchup_analysis']['all_matchups'])}")
    console.print(f"  - Transactions: {len(transactions)}")
    
    # Generate recap
    if no_ai:
        console.print("\n[yellow]Generating data-only recap (no AI narrative)...[/yellow]")
        recap = generate_data_only_recap(analysis, analyzer, player_lookup)
    else:
        console.print("\n[blue]Generating AI-powered recap...[/blue]")
        try:
            generator = RecapGenerator(model=model)
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task2 = progress.add_task("Generating recap sections...", total=None)
                recap = generator.generate_full_recap(analysis)
                progress.update(task2, description="Recap generated!")
        except ValueError as e:
            console.print(f"[red]Error: {e}[/red]")
            console.print("[yellow]Falling back to data-only recap...[/yellow]")
            recap = generate_data_only_recap(analysis, analyzer, player_lookup)
        except Exception as e:
            console.print(f"[red]Error generating AI recap: {e}[/red]")
            console.print("[yellow]Falling back to data-only recap...[/yellow]")
            recap = generate_data_only_recap(analysis, analyzer, player_lookup)
    
    # Write output
    try:
        with open(output, 'w', encoding='utf-8') as f:
            f.write(recap)
        console.print(f"\n[green]✓[/green] Recap saved to [bold]{output}[/bold]")
    except Exception as e:
        console.print(f"[red]Error writing output file: {e}[/red]")
        sys.exit(1)


def format_transaction(transaction: Dict, analyzer: LeagueAnalyzer, player_lookup: Dict[str, str] = None) -> str:
    """Format a single transaction for display."""
    if player_lookup is None:
        player_lookup = {}
    
    trans_type = transaction.get("type", "unknown")
    week = transaction.get("leg", transaction.get("week", "?"))
    timestamp = transaction.get("status_updated", 0)
    
    # Format date
    if timestamp:
        date_str = datetime.fromtimestamp(timestamp / 1000).strftime("%Y-%m-%d")
    else:
        date_str = "Unknown date"
    
    def get_player_name(player_id: str) -> str:
        """Get player name from lookup, fallback to ID if not found."""
        return player_lookup.get(str(player_id), f"Player {player_id}")
    
    if trans_type == "waiver":
        adds = transaction.get("adds", {}) or {}
        drops = transaction.get("drops", {}) or {}
        roster_id = transaction.get("roster_ids", [None])[0] if transaction.get("roster_ids") else None
        team_name = analyzer.get_team_name(roster_id) if roster_id else "Unknown Team"
        
        added_players = [get_player_name(pid) for pid in adds.keys()] if adds else []
        dropped_players = [get_player_name(pid) for pid in drops.keys()] if drops else []
        
        result = f"**Week {week}** ({date_str}): {team_name}"
        if added_players:
            result += f" added {', '.join(added_players[:3])}"
            if len(added_players) > 3:
                result += f" (+{len(added_players) - 3} more)"
        if dropped_players:
            if added_players:
                result += " and"
            result += f" dropped {', '.join(dropped_players[:3])}"
            if len(dropped_players) > 3:
                result += f" (+{len(dropped_players) - 3} more)"
        return result
    
    elif trans_type == "trade":
        roster_ids = transaction.get("roster_ids", [])
        adds = transaction.get("adds", {}) or {}
        drops = transaction.get("drops", {}) or {}
        draft_picks = transaction.get("draft_picks", []) or []
        
        # Group adds/drops by roster
        roster_adds = {}
        roster_drops = {}
        
        for player_id, roster_id in adds.items():
            if roster_id not in roster_adds:
                roster_adds[roster_id] = []
            roster_adds[roster_id].append(get_player_name(player_id))
        
        for player_id, roster_id in drops.items():
            if roster_id not in roster_drops:
                roster_drops[roster_id] = []
            roster_drops[roster_id].append(get_player_name(player_id))
        
        # Group draft picks by new owner (owner_id)
        roster_draft_picks = {}
        for pick in draft_picks:
            owner_id = pick.get("owner_id")
            season = pick.get("season", "?")
            round_num = pick.get("round", "?")
            original_roster_id = pick.get("roster_id")  # Original team that had the pick
            
            if owner_id not in roster_draft_picks:
                roster_draft_picks[owner_id] = []
            
            # Format: "2025 Round 1" or "2025 Round 1 (from TeamName)"
            pick_str = f"{season} Round {round_num}"
            if original_roster_id and original_roster_id != owner_id:
                original_team = analyzer.get_team_name(original_roster_id)
                pick_str += f" (from {original_team})"
            
            roster_draft_picks[owner_id].append(pick_str)
        
        if len(roster_ids) >= 2:
            team1 = analyzer.get_team_name(roster_ids[0])
            team2 = analyzer.get_team_name(roster_ids[1])
            
            result = f"**Week {week}** ({date_str}): {team1} ↔ {team2}\n"
            
            # Team 1 side
            team1_items = []
            if roster_ids[0] in roster_adds:
                players = roster_adds[roster_ids[0]]
                team1_items.extend(players[:5])  # Show more players
                if len(players) > 5:
                    team1_items.append(f"+{len(players) - 5} more players")
            if roster_ids[0] in roster_draft_picks:
                team1_items.extend(roster_draft_picks[roster_ids[0]])
            
            if team1_items:
                result += f"  - {team1} receives: {', '.join(team1_items)}\n"
            
            team1_sends = []
            if roster_ids[0] in roster_drops:
                players = roster_drops[roster_ids[0]]
                team1_sends.extend(players[:5])
                if len(players) > 5:
                    team1_sends.append(f"+{len(players) - 5} more players")
            # Check if team1 is sending picks (picks where original owner is team1 but new owner is team2)
            for pick in draft_picks:
                if pick.get("roster_id") == roster_ids[0] and pick.get("owner_id") == roster_ids[1]:
                    season = pick.get("season", "?")
                    round_num = pick.get("round", "?")
                    team1_sends.append(f"{season} Round {round_num}")
            
            if team1_sends:
                result += f"  - {team1} sends: {', '.join(team1_sends)}\n"
            
            # Team 2 side
            team2_items = []
            if roster_ids[1] in roster_adds:
                players = roster_adds[roster_ids[1]]
                team2_items.extend(players[:5])
                if len(players) > 5:
                    team2_items.append(f"+{len(players) - 5} more players")
            if roster_ids[1] in roster_draft_picks:
                team2_items.extend(roster_draft_picks[roster_ids[1]])
            
            if team2_items:
                result += f"  - {team2} receives: {', '.join(team2_items)}\n"
            
            team2_sends = []
            if roster_ids[1] in roster_drops:
                players = roster_drops[roster_ids[1]]
                team2_sends.extend(players[:5])
                if len(players) > 5:
                    team2_sends.append(f"+{len(players) - 5} more players")
            # Check if team2 is sending picks
            for pick in draft_picks:
                if pick.get("roster_id") == roster_ids[1] and pick.get("owner_id") == roster_ids[0]:
                    season = pick.get("season", "?")
                    round_num = pick.get("round", "?")
                    team2_sends.append(f"{season} Round {round_num}")
            
            if team2_sends:
                result += f"  - {team2} sends: {', '.join(team2_sends)}\n"
            
            return result.rstrip()
        else:
            return f"**Week {week}** ({date_str}): Trade (details unavailable)"
    
    else:
        return f"**Week {week}** ({date_str}): {trans_type} transaction"


def generate_data_only_recap(analysis: Dict, analyzer: Optional[LeagueAnalyzer] = None, player_lookup: Dict[str, str] = None) -> str:
    """Generate a data-only recap without AI narrative."""
    sections = []
    
    league_name = analysis.get("league_info", {}).get("name", "Fantasy League")
    season = analysis.get("league_info", {}).get("season", "2024")
    sections.append(f"# {league_name} - {season} Season Recap\n\n")
    sections.append("---\n\n")
    
    # Executive Summary
    sections.append("## Executive Summary\n\n")
    sections.append(f"This recap covers the {season} season of {league_name}, "
                   f"featuring {analysis['league_info']['total_teams']} teams and "
                   f"{len(analysis['matchup_analysis']['all_matchups'])} total matchups.\n\n")
    sections.append("---\n\n")
    
    # Biggest Blowouts
    sections.append("## Biggest Blowouts\n\n")
    for matchup in analysis['matchup_analysis']['biggest_blowouts'][:10]:
        sections.append(f"**Week {matchup['week']}**: {matchup['winner']} ({matchup['score1'] if matchup['winner'] == matchup['team1'] else matchup['score2']:.2f}) "
                       f"defeated {matchup['loser']} ({matchup['score2'] if matchup['winner'] == matchup['team1'] else matchup['score1']:.2f}) "
                       f"by {matchup['margin']:.2f} points\n\n")
    sections.append("---\n\n")
    
    # Closest Games
    sections.append("## Closest Games\n\n")
    for matchup in analysis['matchup_analysis']['closest_games'][:10]:
        sections.append(f"**Week {matchup['week']}**: {matchup['winner']} ({matchup['score1'] if matchup['winner'] == matchup['team1'] else matchup['score2']:.2f}) "
                       f"defeated {matchup['loser']} ({matchup['score2'] if matchup['winner'] == matchup['team1'] else matchup['score1']:.2f}) "
                       f"by {matchup['margin']:.2f} points\n\n")
    sections.append("---\n\n")
    
    # Power Rankings
    sections.append("## Power Rankings\n\n")
    for i, team in enumerate(analysis['power_rankings'], 1):
        sections.append(f"{i}. **{team['team_name']}** - {team['wins']}-{team['losses']} "
                       f"({team['points_for']:.2f} PF, {team['points_against']:.2f} PA, "
                       f"Avg: {team['avg_points']:.2f})\n")
    sections.append("\n---\n\n")
    
    # Transactions Summary
    transactions_data = analysis.get('transactions', {})
    sections.append("## Transactions Summary\n\n")
    sections.append(f"- **Total Waivers**: {transactions_data.get('total_waivers', 0)}\n")
    sections.append(f"- **Total Trades**: {transactions_data.get('total_trades', 0)}\n")
    sections.append(f"- **Total Transactions**: {transactions_data.get('total_waivers', 0) + transactions_data.get('total_trades', 0)}\n")
    sections.append("\n---\n\n")
    
    # Detailed Transactions
    if analyzer:
        sections.append("## All Transactions\n\n")
        
        # Waivers
        waivers = transactions_data.get('waivers', [])
        if waivers:
            sections.append("### Waiver Claims\n\n")
            # Sort by week and timestamp
            waivers_sorted = sorted(waivers, key=lambda x: (
                x.get("leg", x.get("week", 0)),
                x.get("status_updated", 0)
            ))
            for waiver in waivers_sorted:
                sections.append(f"- {format_transaction(waiver, analyzer, player_lookup)}\n")
            sections.append("\n")
        
        # Trades
        trades = transactions_data.get('trades', [])
        if trades:
            sections.append("### Trades\n\n")
            # Sort by week and timestamp
            trades_sorted = sorted(trades, key=lambda x: (
                x.get("leg", x.get("week", 0)),
                x.get("status_updated", 0)
            ))
            for trade in trades_sorted:
                sections.append(f"{format_transaction(trade, analyzer, player_lookup)}\n")
            sections.append("\n")
        
        sections.append("---\n\n")
    
    # Awards
    sections.append("## Awards\n\n")
    for award in analysis.get('awards', []):
        sections.append(f"- **{award['award']}**: {award['team']} ({award['stat']})\n")
    sections.append("\n---\n\n")
    
    # Statistical Oddities
    sections.append("## Statistical Oddities\n\n")
    for oddity in analysis.get('statistical_oddities', []):
        sections.append(f"- {oddity['description']}\n")
    sections.append("\n---\n\n")
    
    return "".join(sections)


if __name__ == "__main__":
    app()

