from flask import Flask, request, render_template, redirect, url_for
import pandas as pd
import os

app = Flask(__name__)
DATA_FILE = "scores.csv"
PLAYER_FILE = "player_data.csv"
players_df = pd.read_csv(PLAYER_FILE)

if not os.path.exists(DATA_FILE):
    pd.DataFrame(columns=[
        "Team", "Player1", "Player2", "Net1", "Net2", "BestBall", "MatchPlayResult"
    ]).to_csv(DATA_FILE, index=False)

@app.route("/", methods=["GET", "POST"])
def index():
    player_names = players_df["Player"].tolist()

    if request.method == "POST":
        player1 = request.form["player1"]
        player2 = request.form["player2"]
        gross1 = int(request.form["gross1"])
        gross2 = int(request.form["gross2"])
        hcap1 = float(request.form["hcap1"])
        hcap2 = float(request.form["hcap2"])
        match_result = request.form["match_result"]

        net1 = gross1 - hcap1
        net2 = gross2 - hcap2
        best_ball = min(net1, net2)
        team = players_df[players_df["Player"] == player1]["Team"].values[0]

        pd.DataFrame([{
            "Team": team,
            "Player1": player1,
            "Player2": player2,
            "Net1": net1,
            "Net2": net2,
            "BestBall": best_ball,
            "MatchPlayResult": match_result
        }]).to_csv(DATA_FILE, mode="a", header=False, index=False)

        return redirect(url_for("leaderboard"))

    return render_template("index.html", players=player_names)

@app.route("/leaderboard")
def leaderboard():
    df = pd.read_csv(DATA_FILE)
    if df.empty:
        return render_template("leaderboard.html", summary=None)

    summary = df.groupby("Team").agg({
        "BestBall": "sum",
        "MatchPlayResult": lambda x: (x == "Win").sum()
    }).rename(columns={"BestBall": "Total BestBall", "MatchPlayResult": "Match Wins"})

    return render_template("leaderboard.html", summary=summary.reset_index().to_dict(orient="records"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
