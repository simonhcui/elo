
import os
import csv
import json
import re
from collections import defaultdict


# ==========================================
# CONFIGURATION
# ==========================================

INPUT_FOLDER = "./data"
TOP_N = 3

OUTPUT_FILES = {
    1: {
        "csv": "top_1_color_players.csv",
        "json": "top_1_color_players.json"
    },
    2: {
        "csv": "top_2_color_players.csv",
        "json": "top_2_color_players.json"
    },
    3: {
        "csv": "top_3_color_players.csv",
        "json": "top_3_color_players.json"
    },
    4: {
        "csv": "top_4_color_players.csv",
        "json": "top_4_color_players.json"
    },
    5: {
        "csv": "top_5_color_players.csv",
        "json": "top_5_color_players.json"
    }
}


# ==========================================
# DATA AGGREGATION
# ==========================================

stats = defaultdict(
    lambda: defaultdict(
        lambda: {"wins": 0, "losses": 0}
    )
)


def get_color_count(archetype):
    """
    Determine the number of colors in an archetype.

    Examples:
        Rakdos       -> 2
        Selesnya     -> 2
        Jund         -> 3
        Abzan        -> 3
        4c no red    -> 4
        4c no blue   -> 4
        5c           -> 5

    Other archetypes can be added here if needed.
    """

    name = archetype.strip().lower()

    # Explicit 4-color archetypes
    if re.match(r"^4c\b", name):
        return 4

    # Explicit 5-color archetypes
    if re.match(r"^5c\b", name):
        return 5

    one_color = {
        "mono w",
        "mono u",
        "mono b",
        "mono r",
        "mono g"
    }

    # Common 2-color archetypes
    two_color = {
        "azorius",
        "dimir",
        "rakdos",
        "gruul",
        "selesnya",
        "orzhov",
        "izzet",
        "golgari",
        "boros",
        "simic"
    }

    # Common 3-color archetypes
    three_color = {
        "jund",
        "abzan",
        "jeskai",
        "mardu",
        "sultai",
        "temur",
        "bant",
        "esper",
        "grixis",
        "naya"
    }

    if name in two_color:
        return 2

    if name in three_color:
        return 3

    if name in one_color:
        return 1

    return None


def read_files():

    for filename in os.listdir(INPUT_FOLDER):

        if not filename.lower().endswith(".txt"):
            continue

        filepath = os.path.join(INPUT_FOLDER, filename)

        print(f"Reading {filename}...")

        with open(filepath, "r", encoding="utf-8") as file:

            for line_number, line in enumerate(file, start=1):

                line = line.strip()

                if not line:
                    continue

                try:
                    wins, losses, archetype, player = (
                        line.split(",", 3)
                    )

                    wins = int(wins.strip())
                    losses = int(losses.strip())
                    archetype = archetype.strip()
                    player = player.strip()

                    if not archetype or not player:
                        raise ValueError(
                            "Missing archetype or player"
                        )

                    color_count = get_color_count(archetype)

                    if color_count is None:
                        print(
                            f"Unknown archetype: {archetype} "
                            f"in {filename}, line {line_number}. "
                            "Skipping."
                        )
                        continue

                    stats[archetype][player]["wins"] += wins
                    stats[archetype][player]["losses"] += losses

                except ValueError as e:

                    print(
                        f"Skipping invalid line in {filename}, "
                        f"line {line_number}: {line} ({e})"
                    )


# ==========================================
# GENERATE RESULTS
# ==========================================

def generate_results():

    results_by_color = {
        1: {},
        2: {},
        3: {},
        4: {},
        5: {}
    }

    for archetype, players in stats.items():

        color_count = get_color_count(archetype)

        ranked_players = []

        for player, record in players.items():

            wins = record["wins"]
            losses = record["losses"]
            games = wins + losses

            winrate = (
                (wins / games) * 100
                if games > 0 else 0
            )

            ranked_players.append({
                "player": player,
                "wins": wins,
                "losses": losses,
                "games_played": games,
                "winrate": f"{winrate:.2f}%"
            })

        ranked_players.sort(
            key=lambda p: (
                -p["games_played"],
                -p["wins"],
                p["player"].lower()
            )
        )

        results_by_color[color_count][archetype] = (
            ranked_players[:TOP_N]
        )

    return results_by_color


# ==========================================
# EXPORT CSV
# ==========================================

def export_csv(results, filename):

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "Archetype",
            "Rank",
            "Player",
            "Wins",
            "Losses",
            "Games Played",
            "Winrate"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for archetype, players in sorted(results.items()):

            for rank, player in enumerate(players, start=1):

                writer.writerow({
                    "Archetype": archetype,
                    "Rank": rank,
                    "Player": player["player"],
                    "Wins": player["wins"],
                    "Losses": player["losses"],
                    "Games Played": player["games_played"],
                    "Winrate": player["winrate"]
                })

    print(f"CSV exported: {filename}")


# ==========================================
# EXPORT JSON
# ==========================================

def export_json(results, filename):

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"JSON exported: {filename}")


# ==========================================
# MAIN
# ==========================================

def main():

    if not os.path.isdir(INPUT_FOLDER):
        print(f"Input folder not found: {INPUT_FOLDER}")
        return

    read_files()

    results_by_color = generate_results()

    for color_count, results in results_by_color.items():

        csv_filename = OUTPUT_FILES[color_count]["csv"]
        json_filename = OUTPUT_FILES[color_count]["json"]

        export_csv(results, csv_filename)
        export_json(results, json_filename)

    print("\nDone!")

    for color_count, results in results_by_color.items():

        total_archetypes = len(results)

        print(
            f"{color_count}-color archetypes: "
            f"{total_archetypes}"
        )


if __name__ == "__main__":
    main()
