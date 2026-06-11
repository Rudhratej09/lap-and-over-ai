"""
ESPNcricinfo Live Match Scraper - Fixed with auth token
"""

import requests
import json
import time
import argparse
import re
from datetime import datetime

SESSION = requests.Session()

BASE_HEADERS = {
    "accept": "*/*",
    "accept-language": "en-GB,en;q=0.8",
    "origin": "https://www.espncricinfo.com",
    "priority": "u=1, i",
    "referer": "https://www.espncricinfo.com/",
    "sec-ch-ua": '"Chromium";v="148", "Brave";v="148", "Not/A)Brand";v="99"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Linux"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-site",
    "sec-gpc": "1",
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
}

API_URL = (
    "https://hs-consumer-api.espncricinfo.com/v1/pages/match/details"
    "?lang=en&seriesId={series_id}&matchId={match_id}&latest=true"
)


def get_auth_token(match_id: int, series_id: int) -> str:
    """
    Fetch the live score page and extract the x-hsci-auth-token from
    the embedded JS bundle. ESPNcricinfo generates this token client-side
    using a shared secret + expiry timestamp.
    """
    print("  Fetching auth token from live page...")

    page_url = (
        f"https://www.espncricinfo.com/series/ipl-2026-1510719/"
        f"gujarat-titans-vs-rajasthan-royals-qualifier-2-{match_id}/live-cricket-score"
    )

    page_headers = {
        "user-agent": BASE_HEADERS["user-agent"],
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "accept-language": "en-GB,en;q=0.8",
        "sec-fetch-dest": "document",
        "sec-fetch-mode": "navigate",
        "sec-fetch-site": "none",
    }

    resp = SESSION.get(page_url, headers=page_headers, timeout=15)

    # The token is embedded in the page JS as a string matching this pattern
    match = re.search(r'exp=\d+~hmac=[a-f0-9]+', resp.text)
    if match:
        token = match.group(0)
        print(f"  Got token: {token[:40]}...")
        return token

    # If not in HTML, check the JS bundle URLs and fetch them
    js_urls = re.findall(r'src="(/_next/static/chunks/[^"]+\.js)"', resp.text)
    for js_url in js_urls[:5]:  # check first 5 bundles only
        js_resp = SESSION.get(f"https://www.espncricinfo.com{js_url}",
                              headers=page_headers, timeout=10)
        match = re.search(r'exp=\d+~hmac=[a-f0-9]+', js_resp.text)
        if match:
            token = match.group(0)
            print(f"  Got token from JS bundle: {token[:40]}...")
            return token

    return None


def fetch_match_data(match_id: int, series_id: int, token: str = None) -> dict:
    """Fetch match data using the auth token."""
    url = API_URL.format(series_id=series_id, match_id=match_id)
    headers = {**BASE_HEADERS}
    if token:
        headers["x-hsci-auth-token"] = token

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Fetching match {match_id}...")
    resp = SESSION.get(url, headers=headers, timeout=15)

    if resp.status_code == 401 or resp.status_code == 403:
        print(f"  Token expired (HTTP {resp.status_code}), refreshing...")
        return None  # Signal caller to refresh token

    resp.raise_for_status()
    return resp.json()


def parse_and_display(data: dict):
    """Print key match info to terminal."""
    match_info = data.get("match", {})
    print(f"\n{'='*60}")
    print(f"  {match_info.get('title')}  |  {match_info.get('state')}")
    print(f"  {match_info.get('statusText')}")
    print(f"{'='*60}")

    for inning in data.get("scorecard", {}).get("innings", []):
        team = inning.get("team", {}).get("abbreviation", "?")
        print(f"\n  Inn {inning.get('inningNumber')} — {team}: "
              f"{inning.get('runs')}/{inning.get('wickets')} "
              f"({inning.get('overs')} ov)")

        for b in inning.get("inningBatsmen", []):
            if b.get("onStrike") is not None:
                strike = "*" if b.get("onStrike") else " "
                name = b.get("player", {}).get("longName", "?")
                print(f"    {strike} {name}: {b.get('runs')} ({b.get('balls')}b)")

        for bwlr in inning.get("inningBowlers", []):
            if bwlr.get("isCurrent"):
                name = bwlr.get("player", {}).get("longName", "?")
                print(f"    ⚽ {name}: {bwlr.get('overs')} ov  "
                      f"{bwlr.get('wickets')}w/{bwlr.get('conceded')}r")

    # Recent balls
    balls = data.get("recentBallCommentary", {}).get("ballComments", [])
    if balls:
        print("\n  Recent balls:")
        for ball in balls[-6:]:
            icon = "🔴W" if ball.get("isWicket") else (
                   "6️⃣ " if ball.get("isSix") else (
                   "4️⃣ " if ball.get("isFour") else f"  {ball.get('totalRuns', 0)}"))
            print(f"    {icon}  {ball.get('overNumber')}.{ball.get('ballNumber')} "
                  f"— {str(ball.get('commentaryText',''))[:70]}")

    # Win probability
    pred = match_info.get("liveInningPredictions", {})
    if pred:
        print(f"\n  Win prob: {pred.get('homeWinPct')}% / {pred.get('awayWinPct')}%")
    print()


def save_snapshot(data: dict, match_id: int):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"match_{match_id}_{timestamp}.json"
    with open(fname, "w") as f:
        json.dump(data, f, indent=2)
    print(f"  Saved: {fname}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--match_id",  type=int, default=1535464)
    parser.add_argument("--series_id", type=int, default=1510719)
    parser.add_argument("--token",     type=str, default=None,
                        help="Paste x-hsci-auth-token directly (skip auto-fetch)")
    parser.add_argument("--poll",      action="store_true")
    parser.add_argument("--save",      action="store_true")
    parser.add_argument("--interval",  type=int, default=30)
    args = parser.parse_args()

    # Use provided token or try to auto-fetch
    token = args.token
    if not token:
        token = get_auth_token(args.match_id, args.series_id)
    if not token:
        print("Could not get auth token automatically.")
        print("Grab it from DevTools and pass with --token 'exp=...~hmac=...'")
        exit(1)

    print(f"Using token: {token[:40]}...")

    if args.poll:
        print(f"Polling every {args.interval}s. Ctrl+C to stop.\n")
        token_refresh_count = 0
        while True:
            try:
                data = fetch_match_data(args.match_id, args.series_id, token)
                if data is None:
                    # Token expired — try to get a fresh one
                    token = get_auth_token(args.match_id, args.series_id)
                    if not token:
                        print("Token refresh failed. Retrying in 60s...")
                        time.sleep(60)
                        continue
                    data = fetch_match_data(args.match_id, args.series_id, token)

                if data:
                    parse_and_display(data)
                    if args.save:
                        save_snapshot(data, args.match_id)
                    if data.get("match", {}).get("state") == "POST":
                        print("Match finished.")
                        break

                time.sleep(args.interval)
            except KeyboardInterrupt:
                print("\nStopped.")
                break
            except Exception as e:
                print(f"  Error: {e} — retrying in {args.interval}s")
                time.sleep(args.interval)
    else:
        data = fetch_match_data(args.match_id, args.series_id, token)
        if data:
            parse_and_display(data)
            if args.save:
                save_snapshot(data, args.match_id)
        else:
            print("Token expired. Pass a fresh --token from DevTools.")
