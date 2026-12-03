# Owner checklist — Thursday 4 December 2026

In priority order. About 45 minutes in total. Tell the agent when each is done.

## 1. Connect the auto-publisher to YouTube (15 min) — unblocks everything
Full steps: docs/publisher.md, "One-time setup". In short:
1. Google Cloud: open the project Lane 3 already uses → enable "YouTube Data API v3" if not on.
2. OAuth consent screen → make sure it is published, "In production".
3. Credentials → Create OAuth client ID → Web application → redirect URI
   `https://developers.google.com/oauthplayground`.
4. OAuth Playground → gear → "Use your own OAuth credentials" → paste the client ID and secret →
   scopes:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/yt-analytics.readonly`
   → sign in as the account that owns @DayCountFiles, pick the Day Count Files channel →
   "Exchange authorization code for tokens" → copy the refresh token.
5. GitHub → daystorescue-engine → Settings → Secrets and variables → Actions → add
   `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

## 2. Verify the channel in YouTube Studio (5 min)
Settings → Channel → Feature eligibility → verify with a phone number. Needed for:
- videos longer than 15 minutes (the Thai cave and Andes episodes are 18-19 minutes),
- custom thumbnails.

## 3. Channel defaults in YouTube Studio (5 min)
- Settings → Channel → Advanced settings → Audience: "No, set this channel as not made for kids".
- Settings → Upload defaults: category Education; comments on.

## 4. ElevenLabs (10 min)
1. Create an account at elevenlabs.io with the business email.
2. Plan: Creator (about $22/month, 100,000 characters, commercial use) covers a long episode plus its
   Shorts each week. Starter (about $5/month, 30,000 characters) covers Shorts only. Check the current
   prices on the site before paying.
3. Tell the agent when the account exists. The agent opens a secure form for the API key: never paste
   the key into the chat.

## 5. Reach screenshot (2 min, then weekly)
YouTube Studio → Analytics → Reach → screenshot (impressions and click-through rate), send it in chat.

## 6. GitHub privacy (2 min)
GitHub → Settings → Emails → tick "Keep my email addresses private". The public repo's first commit
already shows a personal address; rewriting that history is optional and needs an explicit go-ahead.

## Not needed from you
Uploading, titles, Shorts, scheduling, the playlist, analytics, scripts, research, the visual style:
the agent does these. Still manual in Studio after things publish (YouTube offers no API for them):
each Short's "Related video" → its full episode; end screens; pinned comments.
