import re
from collections import defaultdict

def nba_game_analysis(plays):
    stats_template = lambda: {
        "FG": 0, "FGA": 0, "FG%": "",
        "3P": 0, "3PA": 0, "3P%": "",
        "FT": 0, "FTA": 0, "FT%": "",
        "ORB": 0, "DRB": 0, "TRB": 0,
        "AST": 0, "STL": 0, "BLK": 0,
        "TOV": 0, "PF": 0, "PTS": 0
    }

    game_summary = {"home_team": {"name": None, "players_data": {}},
                    "away_team": {"name": None, "players_data": {}}}

    for play in plays:
        period, remaining, relevant_team, away_team, home_team, away_score, home_score, desc = play.strip().split('|')
        if not game_summary["home_team"]["name"]:
            game_summary["home_team"]["name"] = home_team
        if not game_summary["away_team"]["name"]:
            game_summary["away_team"]["name"] = away_team

        if "makes" in desc or "misses" in desc:
            shooter = re.match(r"([A-Z]\. [A-Za-z'-]+)", desc)
            if not shooter:
                continue
            player = shooter.group(1)
            made = "makes" in desc
            is_three = "3-pt" in desc
            is_free = "free throw" in desc
            team_key = "home_team" if relevant_team == home_team else "away_team"
            pdata = game_summary[team_key]["players_data"].setdefault(player, stats_template())

            if is_free:
                pdata["FTA"] += 1
                if made:
                    pdata["FT"] += 1
                    pdata["PTS"] += 1
            elif is_three:
                pdata["3PA"] += 1
                pdata["FGA"] += 1
                if made:
                    pdata["3P"] += 1
                    pdata["FG"] += 1
                    pdata["PTS"] += 3
            else:
                pdata["FGA"] += 1
                if made:
                    pdata["FG"] += 1
                    pdata["PTS"] += 2

            if made and "(assist by" in desc:
                assist_match = re.search(r"assist by ([A-Z]\. [A-Za-z'-]+)", desc)
                if assist_match:
                    assister = assist_match.group(1)
                    apdata = game_summary[team_key]["players_data"].setdefault(assister, stats_template())
                    apdata["AST"] += 1

        elif "rebound by" in desc:
            rebounder = re.search(r"rebound by ([A-Z]\. [A-Za-z'-]+)", desc)
            if not rebounder:
                continue
            player = rebounder.group(1)
            team_key = "home_team" if relevant_team == home_team else "away_team"
            pdata = game_summary[team_key]["players_data"].setdefault(player, stats_template())
            if "Offensive rebound" in desc:
                pdata["ORB"] += 1
            else:
                pdata["DRB"] += 1
            pdata["TRB"] = pdata["ORB"] + pdata["DRB"]

        elif "steal by" in desc:
            stealer = re.search(r"steal by ([A-Z]\. [A-Za-z'-]+)", desc)
            if stealer:
                player = stealer.group(1)
                team_key = "home_team" if relevant_team != home_team else "away_team"
                pdata = game_summary[team_key]["players_data"].setdefault(player, stats_template())
                pdata["STL"] += 1

        elif "block by" in desc:
            blocker = re.search(r"block by ([A-Z]\. [A-Za-z'-]+)", desc)
            if blocker:
                player = blocker.group(1)
                team_key = "home_team" if relevant_team != home_team else "away_team"
                pdata = game_summary[team_key]["players_data"].setdefault(player, stats_template())
                pdata["BLK"] += 1

        elif "Turnover by" in desc:
            player = re.search(r"Turnover by ([A-Z]\. [A-Za-z'-]+)", desc)
            if player:
                player = player.group(1)
                team_key = "home_team" if relevant_team == home_team else "away_team"
                pdata = game_summary[team_key]["players_data"].setdefault(player, stats_template())
                pdata["TOV"] += 1

        elif "foul by" in desc.lower():
            player = re.search(r"foul by ([A-Z]\. [A-Za-z'-]+)", desc, re.IGNORECASE)
            if player:
                player = player.group(1)
                team_key = "home_team" if relevant_team == home_team else "away_team"
                pdata = game_summary[team_key]["players_data"].setdefault(player, stats_template())
                pdata["PF"] += 1

    for side in ["home_team", "away_team"]:
        for pdata in game_summary[side]["players_data"].values():
            pdata["FG%"] = f"{pdata['FG']/pdata['FGA']:.3f}" if pdata["FGA"] else ""
            pdata["3P%"] = f"{pdata['3P']/pdata['3PA']:.3f}" if pdata["3PA"] else ""
            pdata["FT%"] = f"{pdata['FT']/pdata['FTA']:.3f}" if pdata["FTA"] else ""

    for side in ["home_team", "away_team"]:
        players = list(game_summary[side]["players_data"].items())
        players.sort(key=lambda x: x[1]["PTS"], reverse=True)
        game_summary[side]["players_data"] = [{"player_name": n, **d} for n, d in players]

    return game_summary


def print_nba_game_stats(team_dict):
    headers = [
        "Players", "FG", "FGA", "FG%", "3P", "3PA", "3P%", "FT", "FTA", "FT%",
        "ORB", "DRB", "TRB", "AST", "STL", "BLK", "TOV", "PF", "PTS"
    ]
    print("\t".join(headers))

    totals = {h: 0 for h in headers[1:] if h not in ["FG%", "3P%", "FT%"]}

    for pdata in team_dict["players_data"]:
        row = [
            pdata["player_name"],
            str(pdata["FG"]),
            str(pdata["FGA"]),
            pdata["FG%"],
            str(pdata["3P"]),
            str(pdata["3PA"]),
            pdata["3P%"],
            str(pdata["FT"]),
            str(pdata["FTA"]),
            pdata["FT%"],
            str(pdata["ORB"]),
            str(pdata["DRB"]),
            str(pdata["TRB"]),
            str(pdata["AST"]),
            str(pdata["STL"]),
            str(pdata["BLK"]),
            str(pdata["TOV"]),
            str(pdata["PF"]),
            str(pdata["PTS"]),
        ]
        print("\t".join(row))

        for k in totals:
            if isinstance(pdata.get(k), int):
                totals[k] += pdata[k]

    fg_pct = f"{totals['FG']/totals['FGA']:.3f}" if totals["FGA"] else ""
    tp_pct = f"{totals['3P']/totals['3PA']:.3f}" if totals["3PA"] else ""
    ft_pct = f"{totals['FT']/totals['FTA']:.3f}" if totals["FTA"] else ""

    totals_row = [
        "Team Totals",
        str(totals["FG"]),
        str(totals["FGA"]),
        fg_pct,
        str(totals["3P"]),
        str(totals["3PA"]),
        tp_pct,
        str(totals["FT"]),
        str(totals["FTA"]),
        ft_pct,
        str(totals["ORB"]),
        str(totals["DRB"]),
        str(totals["TRB"]),
        str(totals["AST"]),
        str(totals["STL"]),
        str(totals["BLK"]),
        str(totals["TOV"]),
        str(totals["PF"]),
        str(totals["PTS"]),
    ]
    print("\t".join(totals_row))



def main():
    with open("nba_game_test.txt", "r", encoding="utf-8") as f:
        plays = f.readlines()

    game_summary = nba_game_analysis(plays)

    print(f"\n{game_summary['home_team']['name']} Stats:\n")
    print_nba_game_stats(game_summary["home_team"])

    print(f"\n{game_summary['away_team']['name']} Stats:\n")
    print_nba_game_stats(game_summary["away_team"])


if __name__ == "__main__":
    main()
