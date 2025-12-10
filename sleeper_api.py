"""
Sleeper API client for fetching fantasy football league data.
"""
import requests
import time
from typing import Dict, List, Optional, Any
from datetime import datetime


class SleeperAPI:
    """Client for interacting with Sleeper.com's public API."""
    
    BASE_URL = "https://api.sleeper.app/v1"
    
    def __init__(self, rate_limit_delay: float = 0.1):
        """
        Initialize the Sleeper API client.
        
        Args:
            rate_limit_delay: Delay between API calls in seconds (default: 0.1)
        """
        self.rate_limit_delay = rate_limit_delay
        self.session = requests.Session()
        self.last_request_time = 0
    
    def _rate_limit(self):
        """Enforce rate limiting between requests."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    def _get(self, endpoint: str) -> Optional[Dict]:
        """Make a GET request to the Sleeper API."""
        self._rate_limit()
        url = f"{self.BASE_URL}/{endpoint}"
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def get_league(self, league_id: str) -> Optional[Dict]:
        """Get league information."""
        return self._get(f"league/{league_id}")
    
    def get_league_users(self, league_id: str) -> Optional[List[Dict]]:
        """Get all users in the league."""
        return self._get(f"league/{league_id}/users")
    
    def get_league_rosters(self, league_id: str) -> Optional[List[Dict]]:
        """Get all rosters in the league."""
        return self._get(f"league/{league_id}/rosters")
    
    def get_league_matchups(self, league_id: str, week: int) -> Optional[List[Dict]]:
        """Get matchups for a specific week."""
        return self._get(f"league/{league_id}/matchups/{week}")
    
    def get_league_transactions(self, league_id: str, week: Optional[int] = None) -> Optional[List[Dict]]:
        """Get all transactions for the league, optionally filtered by week."""
        endpoint = f"league/{league_id}/transactions"
        if week:
            endpoint += f"/{week}"
        return self._get(endpoint)
    
    def get_league_drafts(self, league_id: str) -> Optional[List[Dict]]:
        """Get all drafts for the league."""
        return self._get(f"league/{league_id}/drafts")
    
    def get_player(self, player_id: str) -> Optional[Dict]:
        """Get player information."""
        return self._get(f"players/nfl/{player_id}")
    
    def get_all_players(self) -> Optional[Dict]:
        """
        Get all NFL players.
        
        Note: This is a large dataset (~5MB). Should be cached and fetched once per day.
        Returns a dictionary mapping player_id to player info.
        """
        return self._get("players/nfl")
    
    def get_player_stats(self, season: int, week: int) -> Optional[Dict]:
        """
        Get player statistics for a specific week.
        
        Returns a dictionary mapping player_id to stats dict.
        """
        return self._get(f"stats/nfl/regular/{season}/{week}")
    
    def get_nfl_state(self) -> Optional[Dict]:
        """Get current NFL state (current week, season, etc.)."""
        return self._get("state/nfl")
    
    def get_all_matchups(self, league_id: str, season: int) -> Dict[int, List[Dict]]:
        """
        Get all matchups for the entire season.
        
        Returns:
            Dictionary mapping week number to list of matchups
        """
        all_matchups = {}
        
        # First, try to get the current NFL state to determine season length
        nfl_state = self.get_nfl_state()
        if nfl_state and nfl_state.get("season") == season:
            # Regular season is typically weeks 1-18, playoffs weeks 19-22
            max_week = nfl_state.get("week", 18)
        else:
            # Default to 18 weeks if we can't determine
            max_week = 18
        
        # Try to fetch matchups for each week
        for week in range(1, max_week + 1):
            matchups = self.get_league_matchups(league_id, week)
            if matchups:
                all_matchups[week] = matchups
            else:
                # If we get None, the week might not exist yet or season ended
                break
        
        return all_matchups
    
    def get_season_transactions(self, league_id: str, season: int) -> List[Dict]:
        """
        Get all transactions for the season.
        
        Note: Sleeper API requires fetching transactions by week (round).
        We loop through all weeks to collect all transactions.
        """
        all_transactions = []
        
        # First, try to get the current NFL state to determine season length
        nfl_state = self.get_nfl_state()
        if nfl_state and nfl_state.get("season") == season:
            # Regular season is typically weeks 1-18, playoffs weeks 19-22
            max_week = nfl_state.get("week", 18)
        else:
            # Default to 18 weeks if we can't determine
            max_week = 18
        
        # Fetch transactions for each week
        for week in range(1, max_week + 1):
            week_transactions = self.get_league_transactions(league_id, week)
            if week_transactions:
                all_transactions.extend(week_transactions)
        
        return all_transactions

