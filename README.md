# IPL Backend — Flask REST API

## Quick Setup

### 1. Import the database
Open your terminal and run (replace path with where your SQL file is):

```bash
"C:\Program Files\MySQL\MySQL Server 9.5\bin\mysql.exe" -u root -p < IPL_DB.sql
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure `.env`

Edit the `.env` file. Change only your password if needed:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=IPL_DB
```

> ⚠️ The database name is `IPL_DB` (not `IPL_DB2`).

### 4. Start the server

```bash
python app.py
```

Server starts at **http://localhost:5000**

Verify it works by opening: http://localhost:5000/api/health

---

## API Reference

### Health
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/health` | Server + DB connection check |

### Teams
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/teams` | All active teams (includes owner name) |
| GET | `/api/teams/<id>` | Single team detail |
| GET | `/api/teams/<id>/squad?season=17` | Squad for a season |
| GET | `/api/teams/<id>/staff` | Coaching staff |
| GET | `/api/teams/<id>/stats?season=17` | Points table entry |

### Players
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/players` | All players — filter with `role`, `nationality`, `season`, `search` |
| GET | `/api/players/<id>` | Single player |
| GET | `/api/players/<id>/batting` | Career batting stats |
| GET | `/api/players/<id>/bowling` | Career bowling stats |
| GET | `/api/players/<id>/career` | Full career statistics |
| GET | `/api/players/<id>/matches` | Match history |
| GET | `/api/players/<id>/team?season=17` | Which team the player is in |
| POST | `/api/players/sync-stats/<id>` | Recalculate career stats |

### Matches
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/matches?season=17` | All matches — filter with `season`, `team`, `type` |
| GET | `/api/matches/<id>` | Match header |
| GET | `/api/matches/<id>/summary` | Toss, player of match, win margin |
| GET | `/api/matches/<id>/scorecard` | Full scorecard (stored procedure) |
| GET | `/api/matches/<id>/innings` | Innings summary |
| GET | `/api/matches/<id>/innings/<no>/batting` | Batting scorecard |
| GET | `/api/matches/<id>/innings/<no>/bowling` | Bowling scorecard |

### Seasons
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/seasons` | All seasons |
| GET | `/api/seasons/<no>` | Season detail |
| GET | `/api/seasons/<no>/standings` | Points table |
| GET | `/api/seasons/<no>/matches` | All matches in season |
| GET | `/api/seasons/<no>/awards` | Awards |
| GET | `/api/seasons/<no>/top-batsmen?limit=10` | Orange cap leaderboard |
| GET | `/api/seasons/<no>/top-bowlers?limit=10` | Purple cap leaderboard |
| POST | `/api/seasons/<no>/finalize` | Finalize season winner |
| POST | `/api/seasons/<no>/update-nrr` | Recalculate NRR |

### Stats
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/stats/batting?season=17&limit=20` | Batting leaderboard |
| GET | `/api/stats/bowling?season=17&limit=20` | Bowling leaderboard |
| GET | `/api/stats/awards?season=17` | Awards |
| GET | `/api/stats/milestones?season=17` | 50s, 100s, 5-wicket hauls |
| GET | `/api/stats/head-to-head?team1=1&team2=2` | Head-to-head record |
