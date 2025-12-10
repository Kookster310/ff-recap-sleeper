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
                max_tokens=1000
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"[Error generating content: {e}]"
    
    def _format_data_for_ai(self, data: Dict) -> str:
        """Format analysis data as a readable string for AI."""
        import json
        return json.dumps(data, indent=2)
    
    def generate_executive_summary(self, analysis: Dict) -> str:
        """Generate executive summary of the season."""
        prompt = """Create an executive summary for this fantasy football season. 
        Include the league name, number of teams, season highlights, and overall theme of the season."""
        
        data = {
            "league_info": analysis.get("league_info", {}),
            "power_rankings": analysis.get("power_rankings", [])[:3],  # Top 3
            "total_matchups": len(analysis.get("matchup_analysis", {}).get("all_matchups", [])),
        }
        
        return self._generate_section(prompt, data)
    
    def generate_best_moments(self, analysis: Dict) -> str:
        """Generate best moments section."""
        prompt = """Create a "Best Moments" section highlighting the most exciting and impressive 
        performances of the season. Focus on high-scoring games, impressive victories, and standout weeks."""
        
        matchup_analysis = analysis.get("matchup_analysis", {})
        data = {
            "highest_scoring_weeks": matchup_analysis.get("highest_scoring_weeks", [])[:5],
            "biggest_blowouts": matchup_analysis.get("biggest_blowouts", [])[:3],
        }
        
        return self._generate_section(prompt, data)
    
    def generate_worst_moments(self, analysis: Dict) -> str:
        """Generate worst moments section."""
        prompt = """Create a "Worst Moments" section highlighting the most disappointing and 
        heartbreaking moments of the season. Be humorous but empathetic about bad beats and tough losses."""
        
        matchup_analysis = analysis.get("matchup_analysis", {})
        data = {
            "lowest_scoring_weeks": matchup_analysis.get("lowest_scoring_weeks", [])[:5],
            "closest_games": matchup_analysis.get("closest_games", [])[:3],
        }
        
        return self._generate_section(prompt, data)
    
    def generate_blowouts_and_close_calls(self, analysis: Dict) -> str:
        """Generate section on blowouts and close games."""
        prompt = """Create a section about the biggest blowouts and closest games of the season. 
        Highlight the most lopsided victories and the nail-biting finishes that came down to the wire."""
        
        matchup_analysis = analysis.get("matchup_analysis", {})
        data = {
            "biggest_blowouts": matchup_analysis.get("biggest_blowouts", [])[:5],
            "closest_games": matchup_analysis.get("closest_games", [])[:5],
        }
        
        return self._generate_section(prompt, data)
    
    def generate_power_rankings_summary(self, analysis: Dict) -> str:
        """Generate power rankings summary."""
        prompt = """Create a power rankings summary that explains the final standings and 
        analyzes each team's season. Discuss strengths, weaknesses, and what defined each team's year."""
        
        data = {
            "power_rankings": analysis.get("power_rankings", []),
        }
        
        return self._generate_section(prompt, data)
    
    def generate_waiver_wire_analysis(self, analysis: Dict) -> str:
        """Generate waiver wire steals and busts section."""
        prompt = """Create a section analyzing waiver wire activity. Highlight the best pickups, 
        biggest steals, and most impactful waiver claims of the season. Also mention any notable busts."""
        
        data = {
            "transactions": analysis.get("transactions", {}),
        }
        
        return self._generate_section(prompt, data)
    
    def generate_trade_analysis(self, analysis: Dict) -> str:
        """Generate trade grades and analysis."""
        prompt = """Create a trade analysis section that grades the trades made during the season. 
        Identify which trades were lopsided, which were genius moves, and which were fair. 
        Be witty and entertaining in your analysis."""
        
        data = {
            "trades": analysis.get("transactions", {}).get("trades", []),
        }
        
        return self._generate_section(prompt, data)
    
    def generate_awards_ceremony(self, analysis: Dict) -> str:
        """Generate awards ceremony section."""
        prompt = """Create an awards ceremony section that presents fun awards to each team. 
        Include awards like "Luckiest Team", "Injury Plague Survivor", "Trade Troll", "Highest Scorer", 
        "Most Consistent", etc. Make it entertaining and celebratory."""
        
        data = {
            "awards": analysis.get("awards", []),
        }
        
        return self._generate_section(prompt, data)
    
    def generate_statistical_oddities(self, analysis: Dict) -> str:
        """Generate statistical oddities section."""
        prompt = """Create a section highlighting weird and interesting statistical oddities from the season. 
        Include unusual records, strange coincidences, and noteworthy statistical anomalies."""
        
        data = {
            "statistical_oddities": analysis.get("statistical_oddities", []),
            "matchup_analysis": analysis.get("matchup_analysis", {}),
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

