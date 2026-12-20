#!/usr/bin/env python3
"""Discord connector helper — OAuth identify+guilds only.

Usage:
  discord.py me                  GET /users/@me
  discord.py guilds              GET /users/@me/guilds
  discord.py connections         GET /users/@me/connections
  discord.py member <guild_id>   GET /users/@me/guilds/<guild_id>/member
"""
import json
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

ROUTES = {
    "me": "https://discord.com/api/v10/users/@me",
    "guilds": "https://discord.com/api/v10/users/@me/guilds",
    "connections": "https://discord.com/api/v10/users/@me/connections",
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "member" and sys.argv[2].isdigit():
        url = f"https://discord.com/api/v10/users/@me/guilds/{sys.argv[2]}/member"
    elif len(sys.argv) == 2 and sys.argv[1] in ROUTES:
        url = ROUTES[sys.argv[1]]
    else:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "DiscordBot (https://muse.ai, 1.0)"},
    )
    add_surrogate_to_request(request, "custom.discord", allowed_hosts=["discord.com"])
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
        print(json.dumps(read_json_response(response), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
