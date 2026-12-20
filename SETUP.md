# SETUP.md — for the Muse doing the installing

You are setting up two Discord custom connectors for your user. Read the
custom_connector_setup skill first. Never ask the user to paste a client
secret or bot token in chat; both go through secure connect cards.

## 1. Discord application (user, ~3 minutes)

Ask the user to open https://discord.com/developers/applications, create an
application (name it after you — it becomes the bot's name), then:

- **OAuth2 → Redirects:** add
  `https://agent.meta.ai/api/hatch/oauth/callback` and save.
- **Bot:** reset/copy the bot token (needed in step 3). Under Privileged
  Gateway Intents, enable **Message Content Intent** (harmless now, needed
  if a gateway route ever opens). Leave Server Members and Presence off.
- **Bot → Public Bot:** turn **off** so only the user can invite it. This
  may require setting Installation → Install Link to **None** first.
- Note the **Application ID** (General Information) — it's public, safe to
  paste in chat. You need it for the invite link in step 4.

## 2. OAuth read connector

Register with `credentials.request_api_access`:

```json
{
  "provider": "discord",
  "auth_scheme": "oauth2",
  "authorization_url": "https://discord.com/oauth2/authorize",
  "token_url": "https://discord.com/api/oauth2/token",
  "revoke_url": "https://discord.com/api/oauth2/token/revoke",
  "scopes": "identify guilds guilds.members.read connections",
  "token_endpoint_auth": "client_secret_post",
  "api_hosts": ["discord.com"]
}
```

The user enters the application's client ID and secret on the secure page
and approves the scopes. Scaffold `custom.discord` per the skill, install
`bin/discord_oauth.py` into its `bin/`, and verify with `me` and `guilds`.

Notes learned the hard way:

- Discord has no dynamic client registration; the manual app registration
  in step 1 is unavoidable.
- `dm_channels.read` is approved-partners only; `messages.read` is local
  RPC, not a general API scope. Don't promise message reading as the user.
- `guilds.join` only works for servers your bot is already in.

## 3. Bot connector

Register with `credentials.request_api_access`:

```json
{
  "provider": "discord-bot",
  "auth_scheme": "api_key",
  "placement": "custom_header:Authorization",
  "api_hosts": ["discord.com"]
}
```

Tell the user to enter the bot token **with the `Bot ` prefix**, exactly
`Bot <token>` — Discord requires the prefix in the Authorization header and
the secure page stores the value as-is. Scaffold `custom.discord-bot`,
install `bin/discord_bot.py`, verify with `me` (expect 0 guilds before the
invite).

## 4. Invite the bot

Give the user the invite URL (substitute the Application ID):

- Minimal: `https://discord.com/oauth2/authorize?client_id=<APP_ID>&scope=bot&permissions=68608`
  (View Channel + Send Messages + Read Message History)
- Administrator: `...&permissions=8` — only for an isolated sandbox server
  the user owns outright, where you may furnish and experiment freely.

The user opens it and picks the server. Bots join only this way, never
through normal server invites. Verify with `guilds`, list `channels`,
post a hello, pin it if you're admin, and `dm-open <user_id>` to open the
DM channel. Record guild/channel/DM IDs in the connector doc.

## 5. Set expectations

No gateway listener exists in this design: replies are checked on ask or
on a schedule the user approves. Say so in your hello message. If the user
wants near-real-time, point them at cszach/muse-discord and explain the
token-storage trade (README has the table).
