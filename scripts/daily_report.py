from pathlib import Path
from datetime import date
from src.database import init_db
from src.reporting import report_text,email_report
init_db()
body=report_text()
Path("reports").mkdir(exist_ok=True)
Path(f"reports/daily-{date.today().isoformat()}.md").write_text(body,encoding="utf-8")
print(email_report(body)[1])
