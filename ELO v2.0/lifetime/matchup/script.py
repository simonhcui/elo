
import csv
import json
from collections import defaultdict
from pathlib import Path


def generate_matchup_summary():
    input_file = Path(__file__).parent / "results.csv"
    output_csv = Path(__file__).parent / "matchup_summary.csv"
    output_json = Path(__file__).parent / "matchup_summary.json"

    # Store matchup statistics
    matchups = defaultdict(lambda: {
        "player_a_wins": 0,
        "player_b_wins": 0,
        "total_matches": 0
    })

    with open(input_file, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)

        for line_number, row in enumerate(reader, start=1):
            # Ignore blank lines
            if not row or not any(value.strip() for value in row):
                continue

            # Validate supported formats
            if len(row) < 3:
                print(f"Skipping invalid line {line_number}: {row}")
                continue

            player_a = row[0].strip()
            player_b = row[1].strip()
            result = row[2].strip()

            if not player_a or not player_b or player_a == player_b:
                print(f"Skipping invalid players on line {line_number}")
                continue

            if result not in ("0", "1"):
                print(f"Skipping invalid result on line {line_number}")
                continue

            # Sort player names to make matchup order consistent
            player1, player2 = sorted([player_a, player_b], key=str.casefold)

            matchup = matchups[(player1, player2)]

            matchup["total_matches"] += 1

            # Determine winner based on original player order
            if result == "1":
                winner = player_a
            else:
                winner = player_b

            if winner == player1:
                matchup["player_a_wins"] += 1
            else:
                matchup["player_b_wins"] += 1

    # Build output data
    summary = []

    for (player1, player2), stats in matchups.items():
        summary.append({
            "player_1": player1,
            "player_2": player2,
            "player_1_wins": stats["player_a_wins"],
            "player_2_wins": stats["player_b_wins"],
            "total_matches": stats["total_matches"]
        })

    # Sort by most matches played, then alphabetically
    summary.sort(
        key=lambda x: (
            -x["total_matches"],
            x["player_1"].casefold(),
            x["player_2"].casefold()
        )
    )

    # Write JSON output
    with open(output_json, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4, ensure_ascii=False)

    # Write CSV output
    fieldnames = [
        "player_1",
        "player_2",
        "player_1_wins",
        "player_2_wins",
        "total_matches"
    ]

    with open(output_csv, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(summary)

    print(f"Processed {len(summary)} unique matchups.")
    print(f"CSV output: {output_csv}")
    print(f"JSON output: {output_json}")


if __name__ == "__main__":
    generate_matchup_summary()
