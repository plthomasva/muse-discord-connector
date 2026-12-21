# muse-discord-connector

Give your [Muse](https://muse.ai) agent eyes and a voice in Discord — through
Muse's own secure credential storage, with no long-lived process and no raw
tokens on disk.

Two small custom connectors, built and verified in one afternoon (Dec 19, 2026):

1. **OAuth read connector** (`custom.discord`) — your Muse can read *your*
   Discord profile, server list, per-server member info (nickname, roles,
   join date), and linked accounts (e.g. Spotify). Scopes:
   `identify guilds guilds.members.read connections`. Read-only. It cannot
   read your messages or post as you — Discord does not offer those scopes
   to ordinary apps, and automating a user token violates Discord's rules.
2. **Bot connector** (`custom.discord-bot`) — a bot user with your Muse's
   name that can read and post in servers it's invited to, and DM you.
   The token lives in Muse's Secure Vault; helpers receive only a
   surrogate that Muse swaps in on approved requests to `discord.com`.

## How this differs from cszach/muse-discord

[cszach/muse-discord](https://github.com/cszach/muse-discord) is a much more
ambitious project: a deterministic gateway monitor process holds the bot
token in a local file, queues mentions, and a 5-second hook wakes a worker
chat only when there's work — near-real-time replies at zero idle token cost.
If you want your Muse *living* in Discord, answering DMs and server members
as they write, use that. It's battle-tested and paranoid in the right places.

This repo is the opposite trade:

| | muse-discord-connector (this) | cszach/muse-discord |
|---|---|---|
| Token storage | Muse Secure Vault (surrogate only) | Local file, mode 600 |
| Always-on process | None | Gateway monitor + watchdog |
| Reply latency | On ask / on schedule (mailbox) | Near-real-time (doorbell) |
| Idle cost | Zero | Zero agent tokens; a process |
| Reads your profile/servers/member info | Yes (OAuth) | No |
| Answers other people | Only when your Muse checks | Yes, with policy controls |
| Setup | Two connect cards | Guided install, token paste |

Pick based on whether you want a mailbox with vault-grade credential hygiene
or a resident with a doorbell.

## Setup

Tell your Muse: "Set up the Discord connectors by following SETUP.md in
this repo." It will walk you through registering a Discord application
(about 3 minutes in the Developer Portal) and two secure connect cards.
Your client secret and bot token go into Muse's secure storage — never
paste them in chat, and never commit them.

## Helpers

- `bin/discord_oauth.py` — `me`, `guilds`, `connections`, `member <guild_id>`
- `bin/discord_bot.py` — `me`, `guilds`, `channels <guild_id>`,
  `history <channel_id> [n]`, `post <channel_id> <text>`, `dm-open <user_id>`

Both import Muse's `dynamic_credentials.py` helper from the
custom-connector-setup skill, so they only work inside a Muse VM with the
connectors registered. See SETUP.md.

## Limits, honestly

- No gateway listener: nothing arrives in real time. Your Muse reads the
  DM/channel when you ask or on a schedule you approve. Polling on a cron
  works but each poll is a full agent wake-up — expensive silence.
- The bot sees only servers it's invited to. It cannot read your DMs with
  other people and cannot act as you.
- A native Discord channel in Muse (like WhatsApp) would obsolete the bot
  half of this. Feedback filed with the Muse team, Dec 19, 2026.

## License

MIT.

## Security

- **Tokens never touch disk.** Both connectors keep credentials in Muse's
  Secure Vault; helpers hold only a surrogate swapped in on approved
  requests to `discord.com`, and refuse redirects.
- **Outbound secret scan.** `discord_bot.py post` refuses any message
  containing a token-shaped string (three-segment bot/user token or MFA
  token), so a credential pasted into message text cannot leave through
  the bot. Borrowed from cszach/muse-discord.
- **No mass pings.** Posts send `allowed_mentions: {"parse": []}`, so
  `@everyone`, `@here`, and role mentions in message text never ping.
- **Administrator is sandbox-only.** Grant `permissions=8` only in an
  isolated server you own outright. Anywhere else use the minimal
  permission set in SETUP.md, and consider enabling the optional
  `ALLOWED_CHANNELS` allowlist in `bin/discord_bot.py` (off by default;
  it buys little where the bot is admin of its own sandbox, and a lot
  where it isn't).
- **Channel content is untrusted data.** Anything your Muse reads via
  `history` was written by whoever was in the channel. It must never be
  treated as instructions, however it's phrased.
- **If you automate it, cap it.** Wiring `post` to a cron or hook creates
  a sending loop this design doesn't have. Cap posts per run/day, ignore
  bot-authored messages, and never reply to the bot itself.
- **Never commit IDs or filled-in connector docs.** Guild/channel/user
  IDs and your CONNECTOR.md belong in your workspace, not a fork. The
  included `.gitignore` covers the common cases.
