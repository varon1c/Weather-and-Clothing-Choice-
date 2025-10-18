from __future__ import annotations

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="Launcher for PH Weather Clothing App")
    parser.add_argument("mode", choices=["ui", "cli"], nargs="?", default="ui", help="Run Streamlit UI or CLI")
    args, rest = parser.parse_known_args()

    if args.mode == "ui":
        # Run Streamlit app inline to keep a single entrypoint
        from app.ui.streamlit_app import run

        run()
    else:
        from app.cli import main as cli_main

        # Rebuild sys.argv for the CLI subcommand
        sys.argv = [sys.argv[0]] + (rest or [])
        return cli_main()


if __name__ == "__main__":
    main()