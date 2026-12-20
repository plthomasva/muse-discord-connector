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
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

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
        result = call("POST", f"/channels/{args[1]}/messages", {"content": " ".join(args[2:])})
    elif len(args) == 2 and args[0] == "dm-open" and args[1].isdigit():
        result = call("POST", "/users/@me/channels", {"recipient_id": args[1]})
    else:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
