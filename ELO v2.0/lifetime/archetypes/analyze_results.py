
import csv
import json
from collections import defaultdict
from pathlib import Path

INPUT_FILE = "results.txt"
CSV_OUTPUT = "results.csv"
JSON_OUTPUT = "results.json"

TOP_PLAYERS = 3


def normalize_colors(colors):
    """Normalize color combinations for consistent grouping."""
    return colors.strip().lower()


def main():
    input_path = Path(__file__).parent / INPUT_FILE

    if not input_path.exists():
        print(f"Error: {INPUT_FILE} not found.")
        return

    # Structure:
    # color_combination -> player -> statistics
    results = defaultdict(
        lambda: defaultdict(
            lambda: {
                "wins": 0,
                "losses": 0,
                "games": 0
            }
        )
    )

    # Read and process input
    with open(input_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            if not line:
                continue

            try:
                wins, losses, colors, player = line.split(",", 3)

                wins = int(wins.strip())
                losses = int(losses.strip())
                colors = normalize_colors(colors)
                player = player.strip()

                if wins < 0 or losses < 0:
                    raise ValueError("Wins and losses cannot be negative.")

                if not colors or not player:
                    raise ValueError("Colors and player name cannot be empty.")

                player_stats = results[colors][player]

                player_stats["wins"] += wins
                player_stats["losses"] += losses
                player_stats["games"] += wins + losses

            except ValueError as error:
                print(f"Skipping invalid line {line_number}: {line}")
                print(f"Reason: {error}")

    # Generate output data
    output = {}

    for colors, players in sorted(results.items()):
        # Sort by games played, then win rate as a tiebreaker
        sorted_players = sorted(
            players.items(),
            key=lambda item: (
                -item[1]["games"],
                -(
                    item[1]["wins"] / item[1]["games"]
                    if item[1]["games"] > 0 else 0
                ),
                item[0].lower()
            )
        )

        top_players = []

        for player, stats in sorted_players[:TOP_PLAYERS]:
            wins = stats["wins"]
            losses = stats["losses"]
            games = stats["games"]

            winrate = (
                round((wins / games) * 100, 2)
                if games > 0 else 0
            )

            top_players.append({
                "player": player,
                "wins": wins,
                "losses": losses,
                "games": games,
                "winrate": winrate
            })

        output[colors] = {
            "top_3_players": top_players
        }

    # Export JSON
    json_path = input_path.parent / JSON_OUTPUT

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    # Export CSV
    csv_path = input_path.parent / CSV_OUTPUT

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Color Combination",
            "Rank",
            "Player",
            "Wins",
            "Losses",
            "Games",
            "Win Rate (%)"
        ])

        for colors, data in output.items():
            for rank, player in enumerate(
                data["top_3_players"], start=1
            ):
                writer.writerow([
                    colors,
                    rank,
                    player["player"],
                    player["wins"],
                    player["losses"],
                    player["games"],
                    player["winrate"]
                ])

    print("Analysis complete!")
    print(f"CSV created:  {csv_path}")
    print(f"JSON created: {json_path}")


if __name__ == "__main__":
    main()
