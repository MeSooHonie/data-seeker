# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Data Seeker. A document librarian and an independent expert-paging experiment."""
import argparse
import http.client
import json
from pathlib import Path
import sqlite3
import sys

from briefing import ask_local, packet, parse_request
from library_index import build, info, search


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="action", required=True)

    def sub(name, desc, db=False):
        p = cmd.add_parser(name, help=desc, description=desc)
        if db:
            p.add_argument("--db", default="library.sqlite3", type=Path, help="Local SQLite index")
        return p

    studio = sub("studio", "Launch the private desktop studio on loopback.", True)
    studio.set_defaults(db=None)
    studio.add_argument("--source", type=Path, help="Read-only directory. Omit for a folder picker.")
    studio.add_argument("--no-browser", action="store_true")
    request = sub("plan", "Interpret a research instruction without reading any documents.")
    request.add_argument("instruction")
    index = sub("build", "Index text in a selected folder or mounted NAS.", True)
    index.add_argument("instruction", help='For example, "Use 500 GB to study model inference"')
    index.add_argument("--source", type=Path, required=True)
    index.add_argument("--all", action="store_true", help="Index the entire eligible folder, ignoring the topic filter.")
    sub("info", "Show the committed library's counts and byte budget.", True)
    ask = sub("ask", "Retrieve a cited evidence packet. No model runs by default.", True)
    ask.add_argument("question")
    ask.add_argument("--chars", default=6000, type=int, help="Character budget for the entire prompt")
    ask.add_argument("--json", action="store_true")
    ask.add_argument("--model", help="Optional installed local Ollama model. Requires --allow-local-model.")
    ask.add_argument("--allow-local-model", action="store_true",
                     help="Allow sending query and selected text to Ollama on 127.0.0.1. Disable its cloud features first.")
    net = sub("discover", "Online only. Send an explicit public topic to English Wikipedia.")
    net.add_argument("instruction")
    net.add_argument("--out", type=Path, required=True, help="New local collection directory")
    net.add_argument("--count", type=int, default=5)
    net.add_argument("--allow-wikipedia", action="store_true", required=True)
    lab = sub("lab", "Compare a paged synthetic network with a fully resident reference.")
    lab.add_argument("--directory", type=Path, help="Optional writable test directory on a mounted NAS")
    lab.add_argument("--slots", type=int, default=2)
    args = parser.parse_args(argv)
    if args.action == "studio":
        from studio import serve
        return serve(args.source, args.db, not args.no_browser)
    if args.action == "plan":
        value = parse_request(args.instruction)
    elif args.action == "build":
        request = parse_request(args.instruction)
        value = build(args.source, args.db, request["budget_bytes"], "" if args.all else request["topic"])
    elif args.action == "info":
        value = info(args.db)
    elif args.action == "ask":
        if bool(args.model) != args.allow_local_model:
            parser.error("--model and --allow-local-model must be used together.")
        value = packet(args.question, search(args.db, args.question, limit=24), args.chars)
        if args.model and value["sources"]:
            value["answer"] = ask_local(args.model, value["prompt"])
        if not args.json:
            if "answer" in value:
                print("Model draft · check each claim against the cited passages\n")
                print(value["answer"], "\n")
            print(value["prompt"])
            return 0
    elif args.action == "discover":
        from discovery import discover
        value = discover(args.instruction, args.out, args.count)
    elif args.action == "lab":
        from expert_lab import run_lab
        value = run_lab(args.directory, args.slots)
        if not value["verified"]:
            raise RuntimeError("Expert outputs differed from the reference.")
    print(json.dumps(value, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, sqlite3.Error, http.client.HTTPException) as exc:
        print("Data Seeker —", exc, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
