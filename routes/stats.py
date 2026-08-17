from flask import Blueprint, jsonify, request
from db import query

stats_bp = Blueprint("stats", __name__)


# GET /api/stats/batting?season=17&limit=20
@stats_bp.route("/batting", methods=["GET"])
def batting_stats():
    season = request.args.get("season")
    limit  = int(request.args.get("limit", 50))

    if season:
        rows = query("""
            SELECT
                p.player_id,
                p.name,
                p.nationality,
                p.profile_image,
                t.name       AS team_name,
                t.short_name,
                SUM(bs.runs)                                                      AS total_runs,
                MAX(bs.runs)                                                      AS highest_score,
                SUM(bs.balls)                                                     AS total_balls,
                SUM(bs.fours)                                                     AS fours,
                SUM(bs.sixes)                                                     AS sixes,
                COUNT(DISTINCT i.match_id)                                        AS matches,
                ROUND(SUM(bs.runs) * 100.0 / NULLIF(SUM(bs.balls), 0), 2)        AS strike_rate,
                ROUND(SUM(bs.runs) / NULLIF(COUNT(bs.player_id), 0), 2)          AS batting_avg
            FROM Batting_Score bs
            JOIN Innings  i ON i.innings_id = bs.innings_id
            JOIN Matches  m ON m.match_id   = i.match_id
            JOIN Player   p ON p.player_id  = bs.player_id
            JOIN Contract c ON c.player_id  = bs.player_id AND c.season_no = %s
            JOIN Team     t ON t.team_id    = c.team_id
            WHERE m.season_no = %s
            GROUP BY p.player_id, p.name, p.nationality, p.profile_image, t.name, t.short_name
            ORDER BY total_runs DESC
            LIMIT %s
        """, (season, season, limit))
    else:
        rows = query("""
            SELECT * FROM v_batting_stats
            ORDER BY total_runs DESC
            LIMIT %s
        """, (limit,))

    return jsonify(rows)


# GET /api/stats/bowling?season=17&limit=20
@stats_bp.route("/bowling", methods=["GET"])
def bowling_stats():
    season = request.args.get("season")
    limit  = int(request.args.get("limit", 50))

    if season:
        rows = query("""
            SELECT
                p.player_id,
                p.name,
                p.nationality,
                p.profile_image,
                t.name       AS team_name,
                t.short_name,
                SUM(bw.wickets)                                                   AS total_wickets,
                SUM(bw.overs)                                                     AS total_overs,
                SUM(bw.runs_conceded)                                             AS runs_conceded,
                COUNT(DISTINCT i.match_id)                                        AS matches,
                ROUND(SUM(bw.runs_conceded) / NULLIF(SUM(bw.overs), 0), 2)       AS economy,
                ROUND(SUM(bw.runs_conceded) / NULLIF(SUM(bw.wickets), 0), 2)     AS bowling_avg
            FROM Bowling_Score bw
            JOIN Innings  i ON i.innings_id = bw.innings_id
            JOIN Matches  m ON m.match_id   = i.match_id
            JOIN Player   p ON p.player_id  = bw.player_id
            JOIN Contract c ON c.player_id  = bw.player_id AND c.season_no = %s
            JOIN Team     t ON t.team_id    = c.team_id
            WHERE m.season_no = %s
            GROUP BY p.player_id, p.name, p.nationality, p.profile_image, t.name, t.short_name
            ORDER BY total_wickets DESC
            LIMIT %s
        """, (season, season, limit))
    else:
        rows = query("""
            SELECT * FROM v_bowling_stats
            ORDER BY total_wickets DESC
            LIMIT %s
        """, (limit,))

    return jsonify(rows)


# GET /api/stats/awards?season=17
@stats_bp.route("/awards", methods=["GET"])
def awards():
    season = request.args.get("season")
    if season:
        rows = query("""
            SELECT * FROM v_season_awards
            WHERE season_no = %s
            ORDER BY award_name
        """, (season,))
    else:
        rows = query("""
            SELECT * FROM v_season_awards
            ORDER BY season_no DESC, award_name
        """)
    return jsonify(rows)


# GET /api/stats/milestones  — 50s, 100s, 5-wicket hauls
@stats_bp.route("/milestones", methods=["GET"])
def milestones():
    season = request.args.get("season")

    # Fifties and hundreds
    bat_sql = """
        SELECT
            p.player_id, p.name,
            SUM(CASE WHEN bs.runs >= 50 AND bs.runs < 100 THEN 1 ELSE 0 END) AS fifties,
            SUM(CASE WHEN bs.runs >= 100 THEN 1 ELSE 0 END)                   AS hundreds
        FROM Batting_Score bs
        JOIN Player   p ON p.player_id  = bs.player_id
        JOIN Innings  i ON i.innings_id = bs.innings_id
        JOIN Matches  m ON m.match_id   = i.match_id
    """
    bat_params = []
    if season:
        bat_sql += " WHERE m.season_no = %s"
        bat_params.append(season)
    bat_sql += " GROUP BY p.player_id, p.name HAVING (fifties + hundreds) > 0 ORDER BY hundreds DESC, fifties DESC"

    # Five-wicket hauls
    bowl_sql = """
        SELECT
            p.player_id, p.name,
            COUNT(*) AS five_wicket_hauls
        FROM Bowling_Score bw
        JOIN Player  p ON p.player_id  = bw.player_id
        JOIN Innings i ON i.innings_id = bw.innings_id
        JOIN Matches m ON m.match_id   = i.match_id
        WHERE bw.wickets >= 5
    """
    bowl_params = []
    if season:
        bowl_sql += " AND m.season_no = %s"
        bowl_params.append(season)
    bowl_sql += " GROUP BY p.player_id, p.name ORDER BY five_wicket_hauls DESC"

    return jsonify({
        "batting":  query(bat_sql,  bat_params),
        "bowling":  query(bowl_sql, bowl_params)
    })


# GET /api/stats/head-to-head?team1=1&team2=2
@stats_bp.route("/head-to-head", methods=["GET"])
def head_to_head():
    t1 = request.args.get("team1")
    t2 = request.args.get("team2")
    if not t1 or not t2:
        return jsonify({"error": "Provide team1 and team2 query params"}), 400

    rows = query("""
        SELECT
            m.match_id,
            m.match_date,
            m.season_no,
            m.match_type,
            t1.name AS team1_name,
            t2.name AS team2_name,
            tw.name AS winner_name,
            st.name AS venue
        FROM Matches m
        JOIN Team    t1 ON t1.team_id    = m.team1
        JOIN Team    t2 ON t2.team_id    = m.team2
        LEFT JOIN Team   tw ON tw.team_id    = m.winner
        LEFT JOIN Stadium st ON st.stadium_id = m.venue
        WHERE (m.team1 = %s AND m.team2 = %s)
           OR (m.team1 = %s AND m.team2 = %s)
        ORDER BY m.match_date DESC
    """, (t1, t2, t2, t1))

    wins_t1 = sum(1 for r in rows if str(r.get("winner_name") or "") == str(
        next((r2["team1_name"] for r2 in rows if str(r2.get("match_id")) == str(r.get("match_id"))), "")))

    t1_info = query("SELECT name, short_name FROM Team WHERE team_id = %s", (t1,), fetchone=True) or {}
    t2_info = query("SELECT name, short_name FROM Team WHERE team_id = %s", (t2,), fetchone=True) or {}

    wins_team1 = sum(1 for r in rows if r.get("winner_name") == t1_info.get("name"))
    wins_team2 = sum(1 for r in rows if r.get("winner_name") == t2_info.get("name"))

    return jsonify({
        "team1":       t1_info,
        "team2":       t2_info,
        "total":       len(rows),
        "wins_team1":  wins_team1,
        "wins_team2":  wins_team2,
        "no_result":   len(rows) - wins_team1 - wins_team2,
        "matches":     rows
    })
