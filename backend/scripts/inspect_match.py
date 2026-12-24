
import json
from pathlib import Path

FILE_PATH = Path("data/india_vs_australia.json")


def main():
    with FILE_PATH.open("r", encoding="utf-8") as file:
        match = json.load(file)

    info = match["info"]

    print("\n--- MATCH INFORMATION ---")
    print("Teams:", info.get("teams"))
    print("Date:", info.get("dates"))
    print("Venue:", info.get("venue"))
    print("Event:", info.get("event"))
    print("Toss:", info.get("toss"))
    print("Outcome:", info.get("outcome"))

    print("\n--- PLAYERS ---")
    for team, players in info.get("players", {}).items():
        print(team, ":", players)

    print("\n--- INNINGS ---")
    for innings in match.get("innings", []):
        print("\nBatting team:", innings.get("team"))

        for over in innings.get("overs", [])[:2]:
            print("Over:", over.get("over"))

            for delivery in over.get("deliveries", []):
                print(delivery)


if __name__ == "__main__":
    main()
