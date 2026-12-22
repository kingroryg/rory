"""Optional live discovery checks for both installed CLIs. Never submit a turn."""

import asyncio
import json
import os
import sys


async def exchange(process, message, matches):
    """Read past unrelated notifications without printing host configuration."""
    process.stdin.write(json.dumps(message).encode() + b"\n")
    await process.stdin.drain()
    while line := await process.stdout.readline():
        reply = json.loads(line)
        if matches(reply):
            return reply
    raise RuntimeError("Host closed the discovery stream")


async def codex(process):
    reply = await exchange(process, {
        "method": "initialize", "id": 1,
        "params": {"clientInfo": {"name": "rory-check", "version": "1.0.0"}},
    }, lambda msg: msg.get("id") == 1)
    if "result" not in reply:
        raise RuntimeError("Initialization failed")
    process.stdin.write(b'{"method":"initialized"}\n')
    reply = await exchange(process, {
        "method": "skills/list", "id": 2,
        "params": {"cwds": [os.getcwd()], "forceReload": True},
    }, lambda msg: msg.get("id") == 2)
    return sum(skill["name"] == "rory" and skill["enabled"] is True
               for entry in reply["result"]["data"] for skill in entry["skills"])


async def claude(process):
    reply = await exchange(process, {
        "type": "control_request", "request_id": "rory-check",
        "request": {"subtype": "initialize"},
    }, lambda msg: msg.get("type") == "control_response"
       and msg["response"]["request_id"] == "rory-check")
    commands = reply["response"]["response"]["commands"]
    return sum(command["name"] == "rory" for command in commands)


async def check(args, discover):
    process = await asyncio.create_subprocess_exec(
        *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL, limit=16 * 1024 * 1024,
    )
    try:
        return await asyncio.wait_for(discover(process), timeout=30)
    finally:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), timeout=2)
        except asyncio.TimeoutError:
            if process.returncode is None:
                process.kill()
            await asyncio.wait_for(process.wait(), timeout=2)


async def main():
    checks = [
        ("Codex", "rory", codex, ["codex", "app-server", "--listen", "stdio://"]),
        ("Claude Code", "/rory", claude, [
            "claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json",
            "--verbose", "--strict-mcp-config", "--no-session-persistence", "--setting-sources", "user",
        ]),
    ]
    failed = False
    for host, name, discover, args in checks:
        try:
            count = await check(args, discover)
        except (OSError, asyncio.TimeoutError, ValueError, KeyError, TypeError, RuntimeError) as error:
            print(f"{host} discovery failed ({type(error).__name__})", file=sys.stderr)
            failed = True
        else:
            if count == 1:
                print(f"{host} {name}")
            else:
                print(f"{host} expected one {name}, found {count}", file=sys.stderr)
                failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
