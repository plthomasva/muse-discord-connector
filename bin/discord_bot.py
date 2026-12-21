#!/usr/bin/env python3
"""Discord bot helper — your Muse's bot in your server.

Usage:
  discord_bot.py me                        GET /users/@me (bot identity)
  discord_bot.py guilds                    GET /users/@me/guilds
  discord_bot.py channels <guild_id>       GET /guilds/<id>/channels
  discord_bot.py history <channel_id> [n]  GET /channels/<id>/messages?limit=n
  discord_bot.py post <channel_id> <text>  POST /channels/<id>/messages
  discord_bot.py dm-open <user_id>         POST /users/@me/channels
"""
import json
import re
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

# --- Outbound safeguards (borrowed from cszach/muse-discord) ---
# 1. Secret-shape scan: refuse to post anything that looks like a Discord
#    bot/user token (three base64url segments) or an MFA token, so a
#    credential pasted into message text can never leave through post.
TOKEN_SHAPE = re.compile(r"[\w-]{24,}\.[\w-]{6,}\.[\w-]{27,}|mfa\.[\w-]{84,}")


def check_outbound(text):
    if TOKEN_SHAPE.search(text):
        raise SystemExit("refused: message contains a token-shaped string")


# 2. allowed_mentions lockdown on post (below): {"parse": []} makes
#    @everyone/@here/role pings impossible at the API layer.
#
# 3. OPTIONAL channel allowlist for forkers: if you run this bot in a
#    server where it is NOT the admin, or anywhere a wrong-target post
#    would hurt, fill in the channel IDs it may post to and uncomment
#    the check in main(). Left empty/off here: in a sandbox server where
#    the bot is Administrator, the allowlist buys little.
ALLOWED_CHANNELS = set()  # e.g. {"123456789012345678", "234567890123456789"}


BASE = "https://discord.com/api/v10"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(
        BASE + path,
        data=data,
        method=method,
        headers={
            "User-Agent": "DiscordBot (https://muse.ai, 1.0)",
            "Content-Type": "application/json",
        },
    )
    add_surrogate_to_request(request, "custom.discord-bot", allowed_hosts=["discord.com"])
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
        return read_json_response(response)


def main() -> int:
    args = sys.argv[1:]
    if args == ["me"]:
        result = call("GET", "/users/@me")
    elif args == ["guilds"]:
        result = call("GET", "/users/@me/guilds")
    elif len(args) == 2 and args[0] == "channels" and args[1].isdigit():
        result = call("GET", f"/guilds/{args[1]}/channels")
    elif len(args) in (2, 3) and args[0] == "history" and args[1].isdigit():
        limit = int(args[2]) if len(args) == 3 else 20
        result = call("GET", f"/channels/{args[1]}/messages?limit={limit}")
    elif len(args) >= 3 and args[0] == "post" and args[1].isdigit():
        # if ALLOWED_CHANNELS and args[1] not in ALLOWED_CHANNELS:
        #     print("refused: channel not in ALLOWED_CHANNELS", file=sys.stderr)
        #     return 2
        text = " ".join(args[2:])
        check_outbound(text)
        result = call(
            "POST",
            f"/channels/{args[1]}/messages",
            {"content": text, "allowed_mentions": {"parse": []}},
        )
    elif len(args) == 2 and args[0] == "dm-open" and args[1].isdigit():
        result = call("POST", "/users/@me/channels", {"recipient_id": args[1]})
    else:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
