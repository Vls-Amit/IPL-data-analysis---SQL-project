from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

from routes.teams   import teams_bp
from routes.players import players_bp
from routes.matches import matches_bp
from routes.seasons import seasons_bp
from routes.stats   import stats_bp

app = Flask(__name__)

# Allow all origins so the HTML frontend can call the API from file://
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ── Register blueprints ───────────────────────────────────────────────
app.register_blueprint(teams_bp,   url_prefix="/api/teams")
app.register_blueprint(players_bp, url_prefix="/api/players")
app.register_blueprint(matches_bp, url_prefix="/api/matches")
app.register_blueprint(seasons_bp, url_prefix="/api/seasons")
app.register_blueprint(stats_bp,   url_prefix="/api/stats")


# ── Health check ──────────────────────────────────────────────────────
@app.route("/api/health")
def health():
    from db import get_connection
    try:
        conn = get_connection()
        conn.close()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    return jsonify({
        "status": "ok",
        "database": os.getenv("DB_NAME"),
        "db_status": db_status
    })


# ── Error handlers ────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Route not found"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "1") == "1"
    print(f"\n  IPL API running at http://localhost:{port}/api/health\n")
    app.run(debug=debug, port=port)
