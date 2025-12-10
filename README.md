# Sleeper Fantasy Football Season Recap Generator

A comprehensive tool to extract data from Sleeper.com's API and generate an AI-powered season recap for your fantasy football league.

## Features

- **Complete Data Extraction**: Fetches all league data including matchups, rosters, transactions, and standings
- **Comprehensive Analysis**: Calculates metrics for:
  - Best moments & worst moments
  - Biggest blowouts and closest wins
  - Top-scoring weeks and brutal underperformances
  - Power rankings summary
  - Waiver-wire steals & busts
  - Bad beats, miracle wins, and statistical oddities
  - Trade grades (lopsided or genius)
  - Awards (Luckiest Team, Injury Plague Survivor, Trade Troll, etc.)
- **AI-Powered Narrative**: Generates a polished "league newsletter" style recap using OpenAI

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

## Usage

### Basic Usage

```bash
python sleeper_recap.py --league-id YOUR_LEAGUE_ID --season 2024
```

### Options

- `--league-id`: Your Sleeper league ID (required)
- `--season`: Season year (default: current year)
- `--output`: Output file path (default: `recap.md`)
- `--model`: OpenAI model to use (default: `gpt-4`)
- `--no-ai`: Generate data analysis only, without AI narrative

### Finding Your League ID

1. Go to your Sleeper league
2. The league ID is in the URL: `https://sleeper.com/leagues/LEAGUE_ID`

## Example Output

The tool generates a comprehensive markdown file with:

- **Executive Summary**: Season overview
- **Best Moments**: Highlight reel of the season
- **Worst Moments**: Lowlights and disasters
- **Blowouts & Close Calls**: Biggest margins and nail-biters
- **Power Rankings**: Final season rankings
- **Waiver Wire Heroes**: Best pickups of the season
- **Trade Analysis**: Grades for all trades
- **Awards Ceremony**: Fun awards for each team
- **Statistical Oddities**: Weird and interesting stats

## Examples

### Generate a full AI-powered recap
```bash
python sleeper_recap.py --league-id 123456789 --season 2024
```

### Generate recap with custom output file
```bash
python sleeper_recap.py --league-id 123456789 --season 2024 --output my_league_recap.md
```

### Use GPT-3.5 instead of GPT-4 (cheaper, faster)
```bash
python sleeper_recap.py --league-id 123456789 --season 2024 --model gpt-3.5-turbo
```

### Generate data-only recap (no AI, no API key needed)
```bash
python sleeper_recap.py --league-id 123456789 --season 2024 --no-ai
```

## Troubleshooting

### "Could not fetch league data"
- Verify your league ID is correct
- Make sure the season you specified has completed matchups
- Check that the league is public or you have access

### "OpenAI API key required"
- Create a `.env` file with your OpenAI API key
- Or set the `OPENAI_API_KEY` environment variable
- Get your API key from https://platform.openai.com/api-keys

### "No matchups found"
- The season might not have started yet
- Try a different season year
- Some leagues may have different week structures

## API Rate Limits

Sleeper's API is public and doesn't require authentication, but be respectful of rate limits. The tool includes rate limiting (0.1s delay between requests) to avoid overwhelming the API.

## Project Structure

```
sleeper-recap/
├── sleeper_api.py       # Sleeper API client
├── analyzer.py          # Data analysis and statistics
├── recap_generator.py   # AI-powered narrative generation
├── sleeper_recap.py     # Main CLI script
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## License

This project is provided as-is for personal use. Please respect Sleeper.com's API terms of service and OpenAI's usage policies.
