
import os
import json
import asyncio
import logging
from pathlib import Path

import httpx
import feedparser
from telegram import Bot

# ---------------- CONFIGURATION ----------------

TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
CHANNEL_CHAT_ID = os.getenv("CHANNEL_CHAT_ID")
INSTAGRAM_ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

INSTAGRAM_USER_ID = "17841457188912823"
INSTAGRAM_USERNAME = "agp.studios"

REPOS = [
    "agp-studios/agp-studios",
    "agp-studios/Frame-OS",
    "agp-studios/agp-studios.github.io",
]

CHANNELS = [
    "UCPKIbtgWtlmnk1loKhnZZzQ",
    "UCWLHzEX7IUsBJmbmslkUuIQ",
    "UCIVld5mZPMJo_tRy6hCJWdQ",
]

CHANNEL_NAMES = {
    "UCPKIbtgWtlmnk1loKhnZZzQ": "AGP BHARAT",
    "UCWLHzEX7IUsBJmbmslkUuIQ": "Frame OS",
    "UCIVld5mZPMJo_tRy6hCJWdQ": "AGP STUDIOS",
}

GITHUB_STATE_FILE = Path("github_state.json")
YOUTUBE_STATE_FILE = Path("youtube_state.json")
INSTAGRAM_STATE_FILE = Path("instagram_state.json")

GITHUB_API = "https://api.github.com"
YOUTUBE_FEED = "https://www.youtube.com/feeds/videos.xml"
INSTAGRAM_API = "https://graph.facebook.com/v27.0"

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)


# ---------------- STATE MANAGEMENT ----------------

def load_state(file):
    if file.exists():
        try:
            return json.loads(file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            logger.exception("Could not read state file: %s", file)

    return {}


def save_state(file, state):
    file.write_text(
        json.dumps(state, indent=2),
        encoding="utf-8",
    )


# ---------------- TELEGRAM ----------------

async def send_notification(bot, message):
    destinations = list(dict.fromkeys([
        CHAT_ID,
        CHANNEL_CHAT_ID,
    ]))
    failed_destinations = []

    for destination in destinations:
        if not destination:
            continue

        try:
            await bot.send_message(
                chat_id=destination,
                text=message,
            )
            logger.info("Notification sent to Telegram destination.")

        except Exception:
            logger.exception("Could not send notification to a Telegram destination.")
            failed_destinations.append("Telegram")

    if DISCORD_WEBHOOK_URL:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    DISCORD_WEBHOOK_URL,
                    json={"content": message[:2000]},
                )
                response.raise_for_status()
            logger.info("Notification sent to Discord")
        except Exception:
            logger.exception("Could not send notification to Discord")
            failed_destinations.append("Discord")

    if failed_destinations:
        destinations_text = ", ".join(failed_destinations)
        raise RuntimeError(
            f"Notification delivery failed for: {destinations_text}"
        )


# ---------------- GITHUB ----------------

async def github_request(client, endpoint):
    response = await client.get(f"{GITHUB_API}{endpoint}")
    response.raise_for_status()
    return response.json()


async def check_github(bot):
    logger.info("Checking GitHub...")

    state = load_state(GITHUB_STATE_FILE)
    changed = False

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    async with httpx.AsyncClient(
        headers=headers,
        timeout=25,
    ) as client:

        for repo in REPOS:
            try:
                commits = await github_request(
                    client,
                    f"/repos/{repo}/commits?per_page=1",
                )

                if commits:
                    latest = commits[0]
                    sha = latest["sha"]

                    repo_state = state.setdefault(repo, {})
                    old_sha = repo_state.get("commit")

                    if old_sha is None:
                        repo_state["commit"] = sha
                        changed = True
                        logger.info("GitHub commit baseline: %s", repo)

                    elif old_sha != sha:
                        message = latest["commit"]["message"].splitlines()[0]

                        await send_notification(
                            bot,
                            (
                                "🐦‍🔥 New GitHub Commit!\n\n"
                                f"Repository: {repo}\n"
                                f"Commit Message: {message[:300]}\n\n"
                                f"View Commit: {latest['html_url']}"
                            ),
                        )

                        # Advance the cursor only after notification delivery succeeds.
                        repo_state["commit"] = sha
                        changed = True

                # Check latest release independently.
                try:
                    release = await github_request(
                        client,
                        f"/repos/{repo}/releases/latest",
                    )

                    tag = release["tag_name"]
                    repo_state = state.setdefault(repo, {})
                    old_tag = repo_state.get("release")

                    if old_tag is None:
                        repo_state["release"] = tag
                        changed = True
                        logger.info("GitHub release baseline: %s", repo)

                    elif old_tag != tag:
                        await send_notification(
                            bot,
                            (
                                "🎉 New GitHub Release!\n\n"
                                f"Repository: {repo}\n"
                                f"Release: {release.get('name') or tag}\n\n"
                                f"View release: {release['html_url']}"
                            ),
                        )

                        # Advance the cursor only after notification delivery succeeds.
                        repo_state["release"] = tag
                        changed = True

                except httpx.HTTPStatusError as error:
                    if error.response.status_code != 404:
                        raise

            except Exception:
                logger.exception("GitHub check failed: %s", repo)

    if changed:
        save_state(GITHUB_STATE_FILE, state)


# ---------------- YOUTUBE ----------------

async def check_youtube(bot):
    logger.info("Checking YouTube...")

    state = load_state(YOUTUBE_STATE_FILE)

    async with httpx.AsyncClient(timeout=25) as client:

        for channel_id in CHANNELS:
            try:
                response = await client.get(
                    YOUTUBE_FEED,
                    params={"channel_id": channel_id},
                )
                response.raise_for_status()

                feed = feedparser.parse(response.text)
                entries = feed.entries

                if not entries:
                    logger.warning("No feed entries: %s", channel_id)
                    continue

                latest_id = entries[0].get("yt_videoid")

                if not latest_id:
                    logger.warning("Missing video ID: %s", channel_id)
                    continue

                old_video = state.get(channel_id)
                channel_name = CHANNEL_NAMES.get(
                    channel_id,
                    channel_id,
                )

                if old_video is None:
                    state[channel_id] = latest_id
                    save_state(YOUTUBE_STATE_FILE, state)
                    logger.info("YouTube baseline: %s", channel_name)
                    continue

                if old_video == latest_id:
                    continue

                new_videos = []

                for entry in entries:
                    video_id = entry.get("yt_videoid")

                    if video_id == old_video:
                        break

                    if video_id:
                        new_videos.append(entry)

                for video in reversed(new_videos):
                    await send_notification(
                        bot,
                        (
                            "📺 New YouTube Video Upload!\n\n"
                            f"Channel: {channel_name}\n"
                            f"Video: {video.get('title', 'New video')}\n\n"
                            f"Watch here: {video.get('link', '')}"
                        ),
                    )

                state[channel_id] = latest_id
                save_state(YOUTUBE_STATE_FILE, state)

                if new_videos:
                    logger.info(
                        "%s new upload(s): %s",
                        len(new_videos),
                        channel_name,
                    )

            except Exception:
                logger.exception(
                    "YouTube check failed: %s",
                    channel_id,
                )


# ---------------- INSTAGRAM ----------------

async def check_instagram(bot):
    logger.info("Checking Instagram...")

    state = load_state(INSTAGRAM_STATE_FILE)

    try:
        async with httpx.AsyncClient(timeout=25) as client:
            response = await client.get(
                f"{INSTAGRAM_API}/{INSTAGRAM_USER_ID}/media",
                params={
                    "fields": "id,caption,media_type,permalink,timestamp",
                    "limit": 25,
                    "access_token": INSTAGRAM_ACCESS_TOKEN,
                },
            )

            response.raise_for_status()
            data = response.json()

        posts = data.get("data", [])

        if not posts:
            logger.warning("No Instagram media returned.")
            return

        latest_id = posts[0].get("id")

        if not latest_id:
            logger.warning("Instagram post ID missing.")
            return

        old_post = state.get("latest_post")

        if old_post is None:
            state["latest_post"] = latest_id
            save_state(INSTAGRAM_STATE_FILE, state)
            logger.info("Instagram baseline established.")
            return

        if old_post == latest_id:
            return

        new_posts = []

        for post in posts:
            post_id = post.get("id")

            if post_id == old_post:
                break

            if post_id:
                new_posts.append(post)

        for post in reversed(new_posts):
            await send_notification(
                bot,
                (
                    f"📸 New Instagram {post.get('media_type', 'POST')} Upload!\n\n"
                    f"Account: @{INSTAGRAM_USERNAME}\n"
                    f"Caption: {(post.get('caption') or 'No caption')[:700]}\n\n"
                    f"View post: {post.get('permalink', '')}"
                ),
            )

        state["latest_post"] = latest_id
        save_state(INSTAGRAM_STATE_FILE, state)

        if new_posts:
            logger.info(
                "%s new Instagram upload(s) detected.",
                len(new_posts),
            )

    except httpx.HTTPStatusError as error:
        logger.error(
            "Instagram API HTTP %s: %s",
            error.response.status_code,
            error.response.text[:500],
        )

    except Exception:
        logger.exception("Instagram check failed.")


# ---------------- MAIN ----------------

async def main():
    required = {
        "BOT_TOKEN": TOKEN,
        "CHAT_ID": CHAT_ID,
        "CHANNEL_CHAT_ID": CHANNEL_CHAT_ID,
        "INSTAGRAM_ACCESS_TOKEN": INSTAGRAM_ACCESS_TOKEN,
    }

    missing = [
        name for name, value in required.items()
        if not value
    ]

    if missing:
        raise ValueError(
            "Missing environment variables: " + ", ".join(missing)
        )

    logger.info("AGP Notifications one-shot run started.")

    async with Bot(token=TOKEN) as bot:
        await check_github(bot)
        await check_youtube(bot)
        await check_instagram(bot)

    logger.info("All monitoring checks completed.")


if __name__ == "__main__":
    asyncio.run(main())
