import asyncio
import json
from collections import deque
from playwright.async_api import async_playwright

URL = (
    "https://www.espncricinfo.com/series/"
    "ipl-2026-1510719/"
    "gujarat-titans-vs-rajasthan-royals-qualifier-2-1535464/"
    "ball-by-ball-commentary"
)

last_ball = None

match_state = {
    "score": 0,
    "wickets": 0,
    "innings": 1,
    "current_over": 0.0,
    "runs_last_6": deque(maxlen=6),
    "runs_last_12": deque(maxlen=12)
}


def build_ball(latest):

    extras = (
        latest["wides"]
        + latest["noballs"]
        + latest["byes"]
        + latest["legbyes"]
    )

    return {
        "innings": latest["inningNumber"],

        "over": latest["overNumber"],
        "ball": latest["ballNumber"],

        "batter_id": latest["batsmanPlayerId"],
        "non_striker_id": latest["nonStrikerPlayerId"],
        "bowler_id": latest["bowlerPlayerId"],

        "runs": {
            "batter": latest["batsmanRuns"],
            "extras": extras,
            "total": latest["totalRuns"]
        },

        "wicket": latest["isWicket"],
        "dismissal_type": latest["dismissalType"],
        "player_out": latest["outPlayerId"],

        "score": latest["totalInningRuns"],
        "wickets_total": latest["totalInningWickets"],

        "is_four": latest["isFour"],
        "is_six": latest["isSix"],

        "timestamp": latest["timestamp"],

        "commentary": (
            latest["commentTextItems"][0]["html"]
            if latest["commentTextItems"]
            else ""
        )
    }


def update_match_state(ball):

    match_state["score"] = ball["score"]

    match_state["wickets"] = ball["wickets_total"]

    match_state["innings"] = ball["innings"]

    match_state["current_over"] = (
        float(f"{ball['over']}.{ball['ball']}")
    )

    match_state["runs_last_6"].append(
        ball["runs"]["total"]
    )

    match_state["runs_last_12"].append(
        ball["runs"]["total"]
    )


def current_features():

    balls_bowled = (
        int(match_state["current_over"])
        * 6
        + (
            match_state["current_over"]
            - int(match_state["current_over"])
        ) * 10
    )

    overs = max(
        balls_bowled / 6,
        0.1
    )

    current_rr = (
        match_state["score"]
        / overs
    )

    return {
        "score": match_state["score"],
        "wickets": match_state["wickets"],
        "overs": match_state["current_over"],

        "runs_last_6":
            sum(match_state["runs_last_6"]),

        "runs_last_12":
            sum(match_state["runs_last_12"]),

        "current_rr":
            round(current_rr, 2)
    }


async def handle_response(response):

    global last_ball

    if "match/details" not in response.url:
        return

    try:

        data = await response.json()

        balls = (
            data.get("recentBallCommentary", {})
            .get("ballComments", [])
        )

        if not balls:
            return

        latest = balls[-1]

        ball_key = (
            f"{latest['overNumber']}."
            f"{latest['ballNumber']}"
        )

        if ball_key == last_ball:
            return

        last_ball = ball_key

        ball = build_ball(latest)

        update_match_state(ball)

        features = current_features()

        print("\n" + "=" * 80)
        print("NEW BALL")
        print("=" * 80)

        print(
            json.dumps(
                ball,
                indent=2
            )
        )

        print("\nFEATURES")
        print(
            json.dumps(
                features,
                indent=2
            )
        )

    except Exception as e:
        print("ERROR:", e)


async def main():

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled"
            ]
        )

        context = await browser.new_context(
            viewport={
                "width": 1366,
                "height": 768
            }
        )

        page = await context.new_page()

        page.on(
            "response",
            lambda r:
                asyncio.create_task(
                    handle_response(r)
                )
        )

        await page.goto(
            URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        await page.wait_for_timeout(
            5000
        )

        try:
            await page.mouse.click(
                700,
                400
            )
        except:
            pass

        try:
            await page.keyboard.press(
                "Escape"
            )
        except:
            pass

        await page.reload(
            wait_until="domcontentloaded"
        )

        print(
            "Listening for live balls..."
        )

        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
