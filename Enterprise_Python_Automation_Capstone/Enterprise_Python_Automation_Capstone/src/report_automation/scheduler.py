from apscheduler.schedulers.blocking import BlockingScheduler
from .service import run_report


def start_scheduler(minutes: int = 60, api_url: str | None = None) -> None:
    if minutes < 1:
        raise ValueError("Interval must be at least 1 minute.")
    scheduler = BlockingScheduler()

    def job():
        try:
            result = run_report(api_url=api_url) if api_url else run_report()
            print(f"[report completed] {result}")
        except Exception as exc:
            print(f"[report failed] {exc}")

    scheduler.add_job(job, "interval", minutes=minutes, max_instances=1)
    print(f"Report scheduler running every {minutes} minute(s). Press Ctrl+C to stop.")
    scheduler.start()
