# 🏎️ Lap & Over AI

Live F1 race prediction dashboard — win probability and tyre analytics updated in real time.

## What it does
Streams live F1 timing data during a race, extracts 9 engineered features per driver every 10 seconds, and feeds them into an ML model to predict win probability and estimated finish position.

## Architecture
## Features extracted (live, per driver)
1. Current position
2. Gap to leader (seconds)
3. Gap to car ahead (seconds)
4. Current lap
5. Avg lap time last 5 laps
6. Leader avg lap time last 5 laps
7. Tyre compound (SOFT/MEDIUM/HARD, encoded)
8. Tyre age (laps on current set)
9. Pit stops completed

## Tech Stack
- **Data:** FastF1 SignalRClient (live), FastF1 post-session API (historical)
- **Parsing:** Raw SignalR stream via `ast.literal_eval`
- **ML:** XGBoost (in progress)
- **Frontend:** Streamlit (in progress)
- **API:** FastAPI (in progress)

## Current Status
| Component | Status |
|-----------|--------|
| Live data pipeline | ✅ Complete |
| Feature extraction | ✅ Complete |
| Monaco GP 2026 training data | ✅ Collected |
| Historical dataset builder | 🔄 In progress |
| XGBoost model | 🔄 In progress |
| FastAPI endpoint | ⏳ Planned |
| Streamlit dashboard | ⏳ Planned |
| Cricket (IPL) pipeline | ⏳ Planned |

## Setup
```bash
pip install -r requirements.txt

# Install Chrome for Playwright (cricket scraper)
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb
```

## Key Engineering Notes
- FastF1's `session.load()` is post-session only — live data requires parsing the raw SignalR `.txt` file directly
- SignalR stream is Python dict syntax, not JSON — requires `ast.literal_eval()`
- Stint data comes as a list in initial snapshots and dict in incremental updates — both handled
- Race gaps (`GapToLeader`) come as nested dicts in race mode vs strings in qualifying
