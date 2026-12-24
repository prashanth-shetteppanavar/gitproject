# PeakReel AutoPublisher

A cloud-based starter project for managing a legally reusable video queue and publishing approved videos to an authorized YouTube channel.

## Current status

This repository is the **starter scaffold**, not an active uploader yet. No videos will be collected or published until the owner configures storage, source permissions, and YouTube OAuth credentials.

## Planned workflow

1. Accept video submissions from an authorized Telegram bot or approved source catalogue.
2. Keep the original source URL, licence, attribution requirements, and proof of permission with every video.
3. Validate the video file, metadata, duplicate status, and YouTube format requirements.
4. Upload through the official YouTube Data API using OAuth 2.0.
5. Record the YouTube video ID and upload outcome.
6. Notify the owner through Telegram.

## Publishing plan

Target: 3 uploads per day (2 Shorts and 1 regular video), at 09:00, 14:00, and 20:00 India Standard Time. These are intended publishing times; the schedule will only be enabled after the owner completes setup and a private test upload succeeds.

GitHub Actions cron uses UTC. The corresponding UTC times are 03:30, 08:30, and 14:30.

## Safety and rights checks

- Only upload videos that you created, licensed, or have explicit permission to reuse.
- A public Telegram post, public GitHub repository, or downloadable file is not automatically licensed for reuse.
- Do not upload full copyrighted cartoon episodes or clips without permission.
- Keep a source and licence record for every asset.
- Avoid repetitive or minimally changed third-party content; it can create copyright and YouTube monetization problems.
- The first end-to-end test should use a video you own and upload it as **private**.

## Repository layout

- `src/`: application modules
- `config/settings.example.json`: non-secret configuration template
- `queue/manifest.example.json`: example video queue record
- `.github/workflows/pipeline.yml`: manual-only workflow until setup is complete

## Setup overview

1. Create a Google Cloud project and enable **YouTube Data API v3**.
2. Configure an OAuth consent screen and an OAuth client for a desktop application.
3. Obtain an OAuth refresh token for the Google account that owns or manages the target YouTube channel. Use Google's official OAuth flow; never share your password or browser cookies.
4. Create a Telegram bot with [@BotFather](https://t.me/BotFather), then restrict submissions to your Telegram user ID.
5. Choose durable video storage (for example, Google Drive or an object-storage service). Do not store large MP4 files in Git.
6. Add credentials to GitHub Actions Secrets only after the code and OAuth flow are reviewed.

## GitHub Actions secrets (planned)

- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_ALLOWED_USER_ID`

Storage credentials will be added after the storage provider is selected. Never commit secrets to this repository.

## Local development

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
python -m src.scheduler --check
```

The current scheduler only validates configuration and queue records. It does not publish videos yet.

## Scheduling

The workflow is intentionally **manual-only** during setup. After OAuth, storage, rights checks, and a private test upload are verified, add the three UTC cron entries documented above.

## License

The code in this repository is provided under the MIT License. This code licence does not grant rights to any videos or third-party assets processed by the application.
