# PeakReel AutoPublisher

PeakReel is designed to discover candidate videos in public GitHub repositories, validate their provenance and reuse rights, prepare approved media, and publish through connected social platforms.

**Telegram is not part of this architecture.**

## Workflow

1. Search public GitHub repositories for video assets and source catalogues.
2. Inspect repository files, README and licence evidence.
3. Put unknown or ambiguous sources into a review-only queue.
4. Accept only assets whose exact repository/file and upstream licence are in the curated allowlist.
5. Download approved assets to temporary worker storage (never commit large videos to this code repository).
6. Inspect duration, dimensions, codec, file size and SHA-256; reject malformed and duplicate files.
7. Prepare platform-specific versions (Shorts/Reels/vertical and standard landscape).
8. Publish through authorized platform APIs or a connected publishing service.
9. Record source attribution, destination post IDs, timestamps and errors.

## GitHub source discovery

The scanner is designed to search beyond a single repository. Public GitHub search results are **candidates**, not proof of permission. A repository being public, containing an MP4, or having a permissive-looking README does not automatically make every file reusable.

The first curated examples are Blender Foundation open movies mirrored in andreasbotsikas/DemoVideos:

- Big Buck Bunny — CC BY 3.0; official source licence: https://peach.blender.org/about/
- Sintel — CC BY 3.0; official source licence: https://durian.blender.org/sharing/
- Tears of Steel — CC BY 3.0; official source licence: https://mango.blender.org/about/
- Elephants Dream — CC BY 2.5; official source information: https://orange.blender.org/press/

These are examples for testing the discovery and rights pipeline, not an unlimited supply of fresh content. Full-film redistribution requires preserving the credits roll where the original licence instructions require it. Reusing clips requires the corresponding attribution. Review source terms before each new asset is approved.

## Social publishing

The publishing layer will support YouTube and additional platforms through their official APIs or an authorized social publishing provider. Each destination must be explicitly connected and authorized.

Current target cadence: 3 posts per day, planned at 09:00, 14:00 and 20:00 Asia/Kolkata. Intended mix: 2 vertical short-form videos and 1 regular landscape video. A platform may impose different length, aspect-ratio, account-type, review and API requirements.

**Publishing remains disabled** until the target accounts are confirmed, credentials are configured securely, and a private/test post succeeds. The current workflow only discovers and validates candidates; it does not publish.

## Rights, quality and originality safeguards

- Do not download or republish arbitrary copyrighted cartoons, films, TV episodes, creator videos or music.
- Keep the exact source repository, file path, original creator, official licence URL, required attribution and evidence with every asset.
- Unknown licences, non-commercial-only licences, no-derivatives licences, missing permissions, and conflicting terms must be rejected or sent for manual review.
- Respect publicity, privacy, performer/image, trademark, music and third-party embedded-content rights; a video licence may not clear every element.
- Add meaningful original value where appropriate (for example, original narration, educational context, editing and captions). A licence does not guarantee platform monetization eligibility.
- Do not repeat the same source asset across the queue. Store a SHA-256 hash and publishing history.
- Never publish automatically if the rights record is incomplete.

## Repository layout

- src/github_discovery.py: GitHub repository and video-file discovery
- src/rights_gate.py: strict allowlist and licence evidence checks
- src/video_inspector.py: FFprobe metadata inspection
- src/scheduler.py: validation and discovery entry point
- sources/github_sources.json: curated source allowlist
- config/settings.example.json: non-secret configuration
- queue/: generated candidate and approved-asset manifests
- .github/workflows/pipeline.yml: scheduled discovery/validation only

## Metricool publishing adapter

A guarded Metricool REST API adapter is included. It can schedule one video to multiple connected networks in one request and set auto-publishing. Metricool's API is available on Advanced and Custom plans; Free and Starter plans do not include API access. The user must create the API token in Metricool Account Settings > API and store it as a GitHub Secret. Never paste the token into source code or chat.

Required GitHub Actions Secrets:
- METRICOOL_USER_TOKEN
- METRICOOL_USER_ID
- METRICOOL_BLOG_ID

Required GitHub Actions Variable:
- METRICOOL_AUTO_PUBLISH=false initially; change to true only after the account list, rights gate, media handling and test post are verified.

The adapter accepts a public, non-expiring HTTPS media URL. A later worker/storage step must prepare that URL; GitHub raw file links are not intended to be permanent media hosting.

## Setup

1. Confirm which social accounts should receive videos.
2. Connect the relevant channels/accounts to the publishing provider or create official API credentials.
3. Store credentials as GitHub Actions Secrets or in a dedicated secret manager. Never commit OAuth tokens, API keys, cookies or passwords.
4. Choose durable temporary/object storage for media files. GitHub is used for code and manifests, not as a permanent video CDN.
5. Run discovery and review candidate licences.
6. Test one video privately/unlisted as supported by the destination platform.
7. Enable public scheduled publishing only after a successful test and an explicit enable switch.

## Development

Python 3.11+ and FFmpeg/FFprobe are recommended.

    python -m venv .venv
    pip install -r requirements.txt
    python -m src.scheduler --check
    python -m src.scheduler --discover

The discovery command writes candidates and their rights status. It does not publish.

## Code licence

The project code is MIT licensed. This does not grant any rights to third-party video, audio, images, characters or trademarks.
