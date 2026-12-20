import pandas as pd
from pathlib import Path
import shutil

DATA_DIR = Path("data")
OUTPUT_DIR = Path("filtered_data")
OUTPUT_DIR.mkdir(exist_ok=True)

POSITIONS = ["WR", "TE", "CB", "FS", "SS", "DB"]

# Identify relevant players
players = pd.read_csv(DATA_DIR / "players.csv")

filtered_players = players[
    players["nfl_position"].isin(POSITIONS)
]

player_ids = set(filtered_players["nfl_id"])

filtered_players.to_csv(
    OUTPUT_DIR / "players.csv", index=False
)

print(filtered_players["nfl_position"].value_counts())
print(f"Total selected players: {len(player_ids)}")

# Filter all player-based files
files = [
    "combine_results.csv",
    "combine_tracking.csv",
    "player_play.csv",
    "player_career_successes.csv",
    "game_tracking_2023.csv",
    "game_tracking_2024.csv",
    "game_tracking_2025.csv",
]

for filename in files:
    source = DATA_DIR / filename
    destination = OUTPUT_DIR / filename

    original_rows = 0
    filtered_rows = 0

    for i, chunk in enumerate(
        pd.read_csv(source, chunksize=250_000)
    ):
        filtered = chunk[chunk["nfl_id"].isin(player_ids)]

        original_rows += len(chunk)
        filtered_rows += len(filtered)

        filtered.to_csv(
            destination,
            mode="w" if i == 0 else "a",
            header=(i == 0),
            index=False,
        )

    print(f"\n{filename}")
    print(f"Original rows: {original_rows:,}")
    print(f"Filtered rows: {filtered_rows:,}")
    print(f"Original size: {source.stat().st_size / 1e6:.2f} MB")
    print(f"Filtered size: {destination.stat().st_size / 1e6:.2f} MB")

# Games contains game information, not player information
shutil.copy2(
    DATA_DIR / "games.csv",
    OUTPUT_DIR / "games.csv"
)

print("\nFiltering complete!")