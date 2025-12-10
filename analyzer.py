"""
Data analysis module for calculating league statistics and metrics.
"""
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
from datetime import datetime
import statistics


class LeagueAnalyzer:
    """Analyzes league data to extract insights and statistics."""
    
    def __init__(self, league_data: Dict, users: List[Dict], rosters: List[Dict], 
                 matchups: Dict[int, List[Dict]], transactions: List[Dict]):
        """
        Initialize the analyzer with league data.
        
        Args:
            league_data: League information
            users: List of users in the league
            rosters: List of rosters
            matchups: Dictionary of week -> matchups
            transactions: List of all transactions
        """
        self.league_data = league_data
        self.users = {user["user_id"]: user for user in users}
        self.rosters = {roster["roster_id"]: roster for roster in rosters}
        self.matchups = matchups
        self.transactions = transactions
        
        # Build roster_id -> user_id mapping
        self.roster_to_user = {}
        for roster in rosters:
            owner_id = roster.get("owner_id")
            if owner_id:
                self.roster_to_user[roster["roster_id"]] = owner_id
    
    def get_user_name(self, user_id: Optional[str]) -> str:
        """Get display name for a user."""
        if not user_id or user_id not in self.users:
            return "Unknown"
        user = self.users[user_id]
        return user.get("display_name") or user.get("username") or "Unknown"
    
    def get_team_name(self, roster_id: int) -> str:
        """Get team name for a roster."""
        user_id = self.roster_to_user.get(roster_id)
        if not user_id:
            return f"Team {roster_id}"
        return self.get_user_name(user_id)
    
    def is_week_complete(self, week_matchups: List[Dict]) -> bool:
        """
        Check if a week is complete (all teams have points > 0).
        
        A week is incomplete if any team has 0 points, as this indicates
        the week is still in progress (e.g., Friday after Thursday games).
        """
        if not week_matchups:
            return False
        
        # Check all teams in the week - if any have 0 points, week is incomplete
        for matchup in week_matchups:
            points = matchup.get("points", 0)
            if points == 0:
                return False
        
        return True
    
    def analyze_matchups(self) -> Dict:
        """Analyze all matchups to find blowouts, close wins, etc."""
        all_matchup_data = []
        
        for week, week_matchups in self.matchups.items():
            # Skip incomplete weeks (where any team has 0 points)
            if not self.is_week_complete(week_matchups):
                continue
            
            # Group matchups by matchup_id
            matchup_groups = defaultdict(list)
            for matchup in week_matchups:
                matchup_id = matchup.get("matchup_id")
                if matchup_id:
                    matchup_groups[matchup_id].append(matchup)
            
            # Process each matchup
            for matchup_id, matchup_pair in matchup_groups.items():
                if len(matchup_pair) != 2:
                    continue
                
                team1, team2 = matchup_pair
                score1 = team1.get("points", 0)
                score2 = team2.get("points", 0)
                
                roster1 = team1.get("roster_id")
                roster2 = team2.get("roster_id")
                
                margin = abs(score1 - score2)
                total_points = score1 + score2
                
                all_matchup_data.append({
                    "week": week,
                    "team1": self.get_team_name(roster1),
                    "team2": self.get_team_name(roster2),
                    "score1": score1,
                    "score2": score2,
                    "margin": margin,
                    "total_points": total_points,
                    "winner": self.get_team_name(roster1) if score1 > score2 else self.get_team_name(roster2),
                    "loser": self.get_team_name(roster2) if score1 > score2 else self.get_team_name(roster1),
                })
        
        # Sort by margin for blowouts and close games
        sorted_by_margin = sorted(all_matchup_data, key=lambda x: x["margin"], reverse=True)
        sorted_by_total = sorted(all_matchup_data, key=lambda x: x["total_points"], reverse=True)
        
        return {
            "all_matchups": all_matchup_data,
            "biggest_blowouts": sorted_by_margin[:10],
            "closest_games": sorted_by_margin[-10:][::-1],
            "highest_scoring_weeks": sorted_by_total[:10],
            "lowest_scoring_weeks": sorted_by_total[-10:][::-1],
        }
    
    def calculate_power_rankings(self) -> List[Dict]:
        """Calculate power rankings based on points scored, record, and consistency."""
        team_stats = defaultdict(lambda: {
            "wins": 0,
            "losses": 0,
            "points_for": 0,
            "points_against": 0,
            "weekly_scores": [],
            "team_name": "",
        })
        
        # Calculate win/loss records and points
        for week, week_matchups in self.matchups.items():
            # Skip incomplete weeks (where any team has 0 points)
            if not self.is_week_complete(week_matchups):
                continue
            
            matchup_groups = defaultdict(list)
            for matchup in week_matchups:
                matchup_id = matchup.get("matchup_id")
                if matchup_id:
                    matchup_groups[matchup_id].append(matchup)
            
            for matchup_id, matchup_pair in matchup_groups.items():
                if len(matchup_pair) != 2:
                    continue
                
                team1, team2 = matchup_pair
                roster1 = team1.get("roster_id")
                roster2 = team2.get("roster_id")
                score1 = team1.get("points", 0)
                score2 = team2.get("points", 0)
                
                name1 = self.get_team_name(roster1)
                name2 = self.get_team_name(roster2)
                
                team_stats[roster1]["team_name"] = name1
                team_stats[roster1]["points_for"] += score1
                team_stats[roster1]["points_against"] += score2
                team_stats[roster1]["weekly_scores"].append(score1)
                
                team_stats[roster2]["team_name"] = name2
                team_stats[roster2]["points_for"] += score2
                team_stats[roster2]["points_against"] += score1
                team_stats[roster2]["weekly_scores"].append(score2)
                
                if score1 > score2:
                    team_stats[roster1]["wins"] += 1
                    team_stats[roster2]["losses"] += 1
                else:
                    team_stats[roster2]["wins"] += 1
                    team_stats[roster1]["losses"] += 1
        
        # Calculate power ranking score (weighted combination of factors)
        rankings = []
        for roster_id, stats in team_stats.items():
            if not stats["weekly_scores"]:
                continue
            
            win_pct = stats["wins"] / (stats["wins"] + stats["losses"]) if (stats["wins"] + stats["losses"]) > 0 else 0
            avg_points = statistics.mean(stats["weekly_scores"])
            consistency = 1 / (statistics.stdev(stats["weekly_scores"]) + 1) if len(stats["weekly_scores"]) > 1 else 1
            point_differential = stats["points_for"] - stats["points_against"]
            
            # Power ranking formula (adjustable weights)
            power_score = (
                win_pct * 0.4 +
                (avg_points / 150) * 0.3 +  # Normalize to ~150 points/week
                consistency * 0.2 +
                (point_differential / 500) * 0.1  # Normalize to ~500 point differential
            )
            
            rankings.append({
                "team_name": stats["team_name"],
                "roster_id": roster_id,
                "wins": stats["wins"],
                "losses": stats["losses"],
                "points_for": round(stats["points_for"], 2),
                "points_against": round(stats["points_against"], 2),
                "avg_points": round(avg_points, 2),
                "consistency": round(consistency, 4),
                "power_score": round(power_score, 4),
            })
        
        # Sort by power score
        rankings.sort(key=lambda x: x["power_score"], reverse=True)
        return rankings
    
    def calculate_total_points_for(self, api, season: int) -> Dict[int, float]:
        """
        Calculate total Points For including bench players for each roster.
        
        Args:
            api: SleeperAPI instance to fetch player stats
            season: Season year
            
        Returns:
            Dictionary mapping roster_id to total points (including bench)
        """
        roster_total_points = defaultdict(float)
        
        # Get all completed weeks
        completed_weeks = []
        for week, week_matchups in self.matchups.items():
            if self.is_week_complete(week_matchups):
                completed_weeks.append(week)
        
        # For each completed week, get player stats and sum for each roster
        for week in completed_weeks:
            player_stats = api.get_player_stats(season, week)
            if not player_stats:
                continue
            
            # For each roster, sum points for all players
            for roster_id, roster in self.rosters.items():
                players = roster.get("players", [])
                if not players:
                    continue
                
                week_points = 0.0
                for player_id in players:
                    player_id_str = str(player_id)
                    if player_id_str in player_stats:
                        # Get points scored (usually in 'pts' or 'pts_ppr' field)
                        player_week_stats = player_stats[player_id_str]
                        points = player_week_stats.get("pts_ppr") or player_week_stats.get("pts") or 0.0
                        week_points += float(points) if points else 0.0
                
                roster_total_points[roster_id] += week_points
        
        return dict(roster_total_points)
    
    def analyze_transactions(self) -> Dict:
        """Analyze transactions (waivers, trades, etc.)."""
        waivers = []
        trades = []
        
        for transaction in self.transactions:
            transaction_type = transaction.get("type")
            if transaction_type == "waiver":
                waivers.append(transaction)
            elif transaction_type == "trade":
                trades.append(transaction)
        
        return {
            "total_waivers": len(waivers),
            "total_trades": len(trades),
            "waivers": waivers,
            "trades": trades,
        }
    
    def find_statistical_oddities(self) -> List[Dict]:
        """Find interesting statistical oddities."""
        oddities = []
        
        # Analyze weekly scores
        weekly_totals = {}
        for week, week_matchups in self.matchups.items():
            total = sum(m.get("points", 0) for m in week_matchups)
            weekly_totals[week] = total
        
        if weekly_totals:
            max_week = max(weekly_totals.items(), key=lambda x: x[1])
            min_week = min(weekly_totals.items(), key=lambda x: x[1])
            
            oddities.append({
                "type": "highest_scoring_week",
                "week": max_week[0],
                "total_points": max_week[1],
                "description": f"Week {max_week[0]} was the highest scoring week with {max_week[1]:.2f} total points"
            })
            
            oddities.append({
                "type": "lowest_scoring_week",
                "week": min_week[0],
                "total_points": min_week[1],
                "description": f"Week {min_week[0]} was the lowest scoring week with {min_week[1]:.2f} total points"
            })
        
        return oddities
    
    def generate_awards(self) -> List[Dict]:
        """Generate fun awards for teams."""
        awards = []
        
        # Calculate team statistics
        team_stats = defaultdict(lambda: {
            "wins": 0,
            "losses": 0,
            "points_for": 0,
            "points_against": 0,
            "weekly_scores": [],
            "team_name": "",
            "roster_id": None,
        })
        
        for week, week_matchups in self.matchups.items():
            # Skip incomplete weeks (where any team has 0 points)
            if not self.is_week_complete(week_matchups):
                continue
            
            matchup_groups = defaultdict(list)
            for matchup in week_matchups:
                matchup_id = matchup.get("matchup_id")
                if matchup_id:
                    matchup_groups[matchup_id].append(matchup)
            
            for matchup_id, matchup_pair in matchup_groups.items():
                if len(matchup_pair) != 2:
                    continue
                
                team1, team2 = matchup_pair
                roster1 = team1.get("roster_id")
                roster2 = team2.get("roster_id")
                score1 = team1.get("points", 0)
                score2 = team2.get("points", 0)
                
                name1 = self.get_team_name(roster1)
                name2 = self.get_team_name(roster2)
                
                team_stats[roster1]["team_name"] = name1
                team_stats[roster1]["roster_id"] = roster1
                team_stats[roster1]["points_for"] += score1
                team_stats[roster1]["points_against"] += score2
                team_stats[roster1]["weekly_scores"].append(score1)
                
                team_stats[roster2]["team_name"] = name2
                team_stats[roster2]["roster_id"] = roster2
                team_stats[roster2]["points_for"] += score2
                team_stats[roster2]["points_against"] += score1
                team_stats[roster2]["weekly_scores"].append(score2)
                
                if score1 > score2:
                    team_stats[roster1]["wins"] += 1
                    team_stats[roster2]["losses"] += 1
                else:
                    team_stats[roster2]["wins"] += 1
                    team_stats[roster1]["losses"] += 1
        
        if not team_stats:
            return awards
        
        # Highest scorer
        highest_scorer = max(team_stats.values(), key=lambda x: x["points_for"])
        awards.append({
            "award": "Highest Scorer",
            "team": highest_scorer["team_name"],
            "stat": f"{highest_scorer['points_for']:.2f} points"
        })
        
        # Lowest scorer
        lowest_scorer = min(team_stats.values(), key=lambda x: x["points_for"])
        awards.append({
            "award": "Lowest Scorer",
            "team": lowest_scorer["team_name"],
            "stat": f"{lowest_scorer['points_for']:.2f} points"
        })
        
        # Most consistent (lowest std dev)
        most_consistent = min(
            [t for t in team_stats.values() if len(t["weekly_scores"]) > 1],
            key=lambda x: statistics.stdev(x["weekly_scores"]) if len(x["weekly_scores"]) > 1 else float('inf')
        )
        awards.append({
            "award": "Most Consistent",
            "team": most_consistent["team_name"],
            "stat": f"Std dev: {statistics.stdev(most_consistent['weekly_scores']):.2f}"
        })
        
        # Most inconsistent (highest std dev)
        most_inconsistent = max(
            [t for t in team_stats.values() if len(t["weekly_scores"]) > 1],
            key=lambda x: statistics.stdev(x["weekly_scores"]) if len(x["weekly_scores"]) > 1 else 0
        )
        awards.append({
            "award": "Most Inconsistent",
            "team": most_inconsistent["team_name"],
            "stat": f"Std dev: {statistics.stdev(most_inconsistent['weekly_scores']):.2f}"
        })
        
        # Best record
        best_record = max(team_stats.values(), key=lambda x: x["wins"] / (x["wins"] + x["losses"]) if (x["wins"] + x["losses"]) > 0 else 0)
        awards.append({
            "award": "Best Record",
            "team": best_record["team_name"],
            "stat": f"{best_record['wins']}-{best_record['losses']}"
        })
        
        # Worst record
        worst_record = min(team_stats.values(), key=lambda x: x["wins"] / (x["wins"] + x["losses"]) if (x["wins"] + x["losses"]) > 0 else 1)
        awards.append({
            "award": "Worst Record",
            "team": worst_record["team_name"],
            "stat": f"{worst_record['wins']}-{worst_record['losses']}"
        })
        
        return awards
    
    def generate_all_analysis(self) -> Dict:
        """Generate complete analysis of the league."""
        return {
            "matchup_analysis": self.analyze_matchups(),
            "power_rankings": self.calculate_power_rankings(),
            "transactions": self.analyze_transactions(),
            "statistical_oddities": self.find_statistical_oddities(),
            "awards": self.generate_awards(),
            "league_info": {
                "name": self.league_data.get("name", "Unknown League"),
                "season": self.league_data.get("season", "Unknown"),
                "total_teams": len(self.users),
            }
        }

