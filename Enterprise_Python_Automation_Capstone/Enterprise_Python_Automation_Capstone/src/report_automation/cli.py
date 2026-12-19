import argparse
import json
from .service import run_report
from .scheduler import start_scheduler


def main():
    parser = argparse.ArgumentParser(
        prog="reportbot",
        description="Fetch API data and generate PDF, JSON, CSV, and chart reports."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    run_cmd = commands.add_parser("run", help="Generate a report once")
    run_cmd.add_argument("--api-url", help="Optional JSON API URL")
    schedule_cmd = commands.add_parser("schedule", help="Generate reports repeatedly")
    schedule_cmd.add_argument("--minutes", type=int, default=60)
    schedule_cmd.add_argument("--api-url", help="Optional JSON API URL")
    api_cmd = commands.add_parser("serve", help="Start the REST API")
    api_cmd.add_argument("--host", default="127.0.0.1")
    api_cmd.add_argument("--port", type=int, default=8000)

    args = parser.parse_args()
    if args.command == "run":
        result = run_report(api_url=args.api_url) if args.api_url else run_report()
        print(json.dumps(result, indent=2))
    elif args.command == "schedule":
        start_scheduler(args.minutes, args.api_url)
    elif args.command == "serve":
        import uvicorn
        uvicorn.run("report_automation.api:app", host=args.host, port=args.port, reload=False)
