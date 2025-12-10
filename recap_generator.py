"""
AI-powered recap generator that creates narrative content from league analysis.
"""
import os
from typing import Dict, Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class RecapGenerator:
    """Generates AI-powered narrative recaps from league analysis."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4"):
        """
        Initialize the recap generator.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: OpenAI model to use (default: gpt-4)
        """
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY env var or pass api_key parameter.")
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def _generate_section(self, prompt: str, analysis_data: Dict) -> str:
        """Generate a single section of the recap."""
        system_prompt = """You are a witty and engaging fantasy football writer. 
        Create entertaining, detailed narratives about fantasy football leagues. 
        Be humorous but fair, and include specific details from the data provided.
        Write in a "league newsletter" style that would be fun to read for league members."""
        
        user_prompt = f"""{prompt}

Here is the relevant data:
{self._format_data_for_ai(analysis_data)}

Generate a detailed, engaging narrative section (2-4 paragraphs) based on this data."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.8,
                max_tokens=500  # Reduced from 1000 to save tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"[Error generating content: {e}]"
    
    def _format_data_for_ai(self, data: Dict) -> str:
        """Format analysis data as a minimal summary string for AI."""
        # Create a concise text summary instead of full JSON
        summary_parts = []
        
        if "league_info" in data:
            info = data["league_info"]
            summary_parts.append(f"League: {info.get('name', 'Unknown')}, {info.get('total_teams', 0)} teams")
        
        if "power_rankings" in data:
            rankings = data["power_rankings"]
            if isinstance(rankings, list) and len(rankings) > 0:
                top_3 = rankings[:3]
                team_strs = [f"{r.get('team_name', 'Unknown')} ({r.get('wins', 0)}-{r.get('losses', 0)})" for r in top_3]
                summary_parts.append(f"Top 3 teams: {', '.join(team_strs)}")
        
        if "biggest_blowouts" in data:
            blowouts = data["biggest_blowouts"]
            if isinstance(blowouts, list) and len(blowouts) > 0:
                biggest = blowouts[0]
                summary_parts.append(f"Biggest blowout: {biggest.get('winner', 'Unknown')} beat {biggest.get('loser', 'Unknown')} by {biggest.get('margin', 0):.1f} points in Week {biggest.get('week', '?')}")
        
        if "closest_games" in data:
            closest = data["closest_games"]
            if isinstance(closest, list) and len(closest) > 0:
                game = closest[0]
                summary_parts.append(f"Closest game: {game.get('winner', 'Unknown')} beat {game.get('loser', 'Unknown')} by {game.get('margin', 0):.1f} points in Week {game.get('week', '?')}")
        
        if "awards" in data:
            awards = data["awards"]
            if isinstance(awards, list):
                award_strs = [f"{a.get('award', 'Unknown')} - {a.get('team', 'Unknown')}" for a in awards[:3]]
                summary_parts.append(f"Notable awards: {', '.join(award_strs)}")
        
        return "\n".join(summary_parts) if summary_parts else "No summary data available"
    
    def generate_executive_summary(self, analysis: Dict) -> str:
        """Generate executive summary of the season."""
        prompt = """Create a brief 2-paragraph executive summary for this fantasy football season. 
        Include the league name, number of teams, and overall theme of the season."""
        
        data = {
            "league_info": analysis.get("league_info", {}),
            "power_rankings": analysis.get("power_rankings", [])[:3],  # Top 3 only
        }
        
        return self._generate_section(prompt, data)
    
    def generate_best_moments(self, analysis: Dict) -> str:
        """Generate best moments section."""
        prompt = """Create a brief 2-paragraph "Best Moments" section highlighting the most exciting 
        performances of the season. Focus on high-scoring games and impressive victories."""
        
        matchup_analysis = analysis.get("matchup_analysis", {})
        data = {
            "biggest_blowouts": matchup_analysis.get("biggest_blowouts", [])[:2],  # Only top 2
        }
        
        return self._generate_section(prompt, data)
    
    def generate_worst_moments(self, analysis: Dict) -> str:
        """Generate worst moments section."""
        prompt = """Create a brief 2-paragraph "Worst Moments" section highlighting the most disappointing 
        moments of the season. Be humorous but empathetic about bad beats."""
        
        matchup_analysis = analysis.get("matchup_analysis", {})
        data = {
            "closest_games": matchup_analysis.get("closest_games", [])[:2],  # Only top 2
        }
        
        return self._generate_section(prompt, data)
    
    def generate_blowouts_and_close_calls(self, analysis: Dict) -> str:
        """Generate section on blowouts and close games."""
        prompt = """Create a brief 2-paragraph section about the biggest blowouts and closest games. 
        Highlight the most lopsided victories and nail-biting finishes."""
        
        matchup_analysis = analysis.get("matchup_analysis", {})
        data = {
            "biggest_blowouts": matchup_analysis.get("biggest_blowouts", [])[:1],  # Only top 1
            "closest_games": matchup_analysis.get("closest_games", [])[:1],  # Only top 1
        }
        
        return self._generate_section(prompt, data)
    
    def generate_power_rankings_summary(self, analysis: Dict) -> str:
        """Generate power rankings summary."""
        prompt = """Create a brief 2-paragraph summary about the season's power rankings. 
        Highlight the top teams and any surprising performances."""
        
        data = {
            "power_rankings": analysis.get("power_rankings", [])[:5],  # Only top 5
        }
        
        return self._generate_section(prompt, data)
    
    def generate_waiver_wire_analysis(self, analysis: Dict) -> str:
        """Generate waiver wire steals and busts section."""
        prompt = """Create a brief 2-paragraph section about waiver wire activity. 
        Highlight the most active teams and overall waiver activity level."""
        
        transactions = analysis.get("transactions", {})
        data = {
            "total_waivers": transactions.get("total_waivers", 0),
            "total_trades": transactions.get("total_trades", 0),
        }
        
        return self._generate_section(prompt, data)
    
    def generate_trade_analysis(self, analysis: Dict) -> str:
        """Generate trade grades and analysis."""
        prompt = """Create a brief 2-paragraph section about trades made during the season. 
        Comment on trade activity level and any notable patterns."""
        
        transactions = analysis.get("transactions", {})
        trades = transactions.get("trades", [])
        data = {
            "total_trades": len(trades),
        }
        
        return self._generate_section(prompt, data)
    
    def generate_awards_ceremony(self, analysis: Dict) -> str:
        """Generate awards ceremony section."""
        prompt = """Create a brief 2-paragraph introduction to the awards ceremony. 
        Set the tone for celebrating the season's achievements."""
        
        data = {
            "awards": analysis.get("awards", [])[:3],  # Only top 3 awards
        }
        
        return self._generate_section(prompt, data)
    
    def generate_statistical_oddities(self, analysis: Dict) -> str:
        """Generate statistical oddities section."""
        prompt = """Create a brief 2-paragraph section about interesting statistical oddities from the season."""
        
        oddities = analysis.get("statistical_oddities", [])
        data = {
            "statistical_oddities": oddities[:2] if oddities else [],  # Only top 2
        }
        
        return self._generate_section(prompt, data)
    
    def generate_full_recap(self, analysis: Dict) -> str:
        """Generate the complete season recap."""
        sections = []
        
        # Header
        league_name = analysis.get("league_info", {}).get("name", "Fantasy League")
        season = analysis.get("league_info", {}).get("season", "2024")
        sections.append(f"# {league_name} - {season} Season Recap\n\n")
        sections.append("---\n\n")
        
        # Executive Summary
        sections.append("## Executive Summary\n\n")
        sections.append(self.generate_executive_summary(analysis))
        sections.append("\n\n---\n\n")
        
        # Best Moments
        sections.append("## Best Moments\n\n")
        sections.append(self.generate_best_moments(analysis))
        sections.append("\n\n---\n\n")
        
        # Worst Moments
        sections.append("## Worst Moments\n\n")
        sections.append(self.generate_worst_moments(analysis))
        sections.append("\n\n---\n\n")
        
        # Blowouts & Close Calls
        sections.append("## Blowouts & Close Calls\n\n")
        sections.append(self.generate_blowouts_and_close_calls(analysis))
        sections.append("\n\n---\n\n")
        
        # Power Rankings
        sections.append("## Power Rankings Summary\n\n")
        sections.append(self.generate_power_rankings_summary(analysis))
        sections.append("\n\n### Final Rankings\n\n")
        power_rankings = analysis.get("power_rankings", [])
        for i, team in enumerate(power_rankings, 1):
            sections.append(f"{i}. **{team['team_name']}** - {team['wins']}-{team['losses']} "
                          f"({team['points_for']:.2f} PF, {team['points_against']:.2f} PA)\n")
        sections.append("\n---\n\n")
        
        # Waiver Wire
        sections.append("## Waiver Wire Heroes & Villains\n\n")
        sections.append(self.generate_waiver_wire_analysis(analysis))
        sections.append("\n\n---\n\n")
        
        # Trade Analysis
        sections.append("## Trade Analysis\n\n")
        sections.append(self.generate_trade_analysis(analysis))
        sections.append("\n\n---\n\n")
        
        # Awards
        sections.append("## Awards Ceremony 🏆\n\n")
        sections.append(self.generate_awards_ceremony(analysis))
        sections.append("\n\n### Award Winners\n\n")
        for award in analysis.get("awards", []):
            sections.append(f"- **{award['award']}**: {award['team']} ({award['stat']})\n")
        sections.append("\n---\n\n")
        
        # Statistical Oddities
        sections.append("## Statistical Oddities\n\n")
        sections.append(self.generate_statistical_oddities(analysis))
        sections.append("\n\n---\n\n")
        
        # Footer
        sections.append(f"\n*Generated for {league_name} - {season} Season*\n")
        
        return "".join(sections)

