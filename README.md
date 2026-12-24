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

## High-priority creative candidate: Biscuit

The Studio's official OS Video page independently lists **Biscuit: From Stray Dog to Superhero** as a 60-second vertical 9:16 animated short under CC BY 4.0 and explicitly permits dubbing, re-editing and commercial reuse with attribution:
https://www.thestudio.io/osvideo/

The public GitHub source includes the film, scene clips, script, narration and prompts:
https://github.com/dlaneycreative-design/studio-open

Creative treatment to test (not a claim of guaranteed virality):
- Open on the strongest emotional visual in the first 1–2 seconds, not a logo or slow title card.
- Produce an original Kannada dub with a natural local voice; replace or re-score the existing audio only with music whose commercial rights are documented.
- Keep the 9:16 frame, readable Kannada captions and fast but coherent scene pacing.
- Give the short a fresh Kannada title and a strong emotional payoff; include the required CC BY 4.0 credit and state that it was dubbed/edited.
- Use the source scene files to create a genuinely new edit rather than simply reposting the same finished MP4.

Validation note: the official page and repository README call the finished short 60 seconds, while the bundled production script says 100 seconds. The actual MP4 duration must be checked before approving an export.

The candidate is ranked for creative potential, not predicted views. It stays in manual asset validation until its exact media file, soundtrack and licence record are checked.

## Social publishing

The publishing layer will support YouTube and additional platforms through their official APIs or an authorized social publishing provider. Each destination must be explicitly connected and authorized.

Growth target: work towards 3 YouTube Shorts per day, using 09:00, 14:00 and 20:00 Asia/Kolkata as initial test slots. This is a future target, not an active publishing automation: the current GitHub Actions workflow runs discovery only. Begin with one carefully reviewed upload per day, measure the channel's own retention and engagement, and increase cadence only when quality remains stable. See `docs/shorts-growth-experiment.md` for the testing plan.

**Publishing remains disabled** until the target accounts are confirmed, credentials are configured securely, and a private/test post succeeds. The current workflow only discovers and validates candidates; it does not publish.

## Content selection strategy

Prioritize vertical-first stories with a clear first-second hook, emotional stakes or relatable humour, a distinct payoff, strong visual clarity, and enough source material for a meaningful localized remake. For India, Meta's 2026 study reports strong engagement across comedy, lifestyle/fitness, fashion/beauty and sports; use this as a broad signal, then let each connected account's own watch-time, retention, shares and saves decide what to make more of:
https://about.fb.com/news/2026/06/reels-is-shaping-indias-video-first-future-across-gen-z-women-bharat/

Use a rolling test: compare several hook/caption variants, then promote only concepts that outperform the channel's own baseline. Do not label a video "viral" based on repository stars, search rank or a creative score.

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


## First YouTube publication

The first PeakReel test Short, **Biscuit: From Stray Dog to Superhero**, was published publicly on 2026-12-25 at 02:35 Asia/Kolkata through the connected Metricool YouTube account.

- YouTube Short: https://www.youtube.com/shorts/vtsWtgPLqfA
- Title: ಒಂದು ಬೀದಿನಾಯಿಯ ನಿಜವಾದ ಶಕ್ತಿ ಪ್ರೀತಿ ❤️ | Biscuit #Shorts
- Visibility: Public
- Source: The Studio, https://www.thestudio.io/osvideo/
- Licence/credit: CC BY 4.0; “Biscuit by The Studio (thestudio.io), CC BY 4.0”
- Media used: original English-language video and soundtrack; no Kannada dubbing or custom re-edit was applied in this first test.

This is a first publishing smoke test, not proof of audience growth. The next step is to collect YouTube retention and engagement data, then create original Kannada-first edits and compare their performance. Do not re-upload this same file.
