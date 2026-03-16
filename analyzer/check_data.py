import pandas as pd
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
from pathlib import Path
import json
from datetime import datetime


@dataclass
class CheckData:
    name: str
    status: str
    details: Dict[str, Any]


class CheckDataManager:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.df = None
        self.checks: List[CheckData] = []

    def load_data(self) -> None:
        """Load dataset into a pandas DataFrame."""
        path = Path(self.csv_path)

        if not path.exists():
            raise FileNotFoundError(f"Dataset not found: {self.csv_path}")

        self.df = pd.read_csv(path)

    def run_all_checks(self) -> None:
        """Run all quality checks."""
        if self.df is None:
            raise ValueError("Data not loaded. Run load_data() first.")

        self.checks = []

        self.checks.append(self.check_missing_values())
        self.checks.append(self.check_duplicates())
        self.checks.append(self.check_basic_info())

    def check_missing_values(self) -> CheckData:
        """Check for missing values."""
        missing_counts = self.df.isna().sum()
        total_missing = int(missing_counts.sum())

        status = "PASS" if total_missing == 0 else "FAIL"

        return CheckData(
            name="Missing Values",
            status=status,
            details={
                "total_missing": total_missing,
                "missing_by_column": missing_counts.to_dict()
            }
        )

    def check_duplicates(self) -> CheckData:
        """Check for duplicate rows."""
        duplicate_count = int(self.df.duplicated().sum())

        status = "PASS" if duplicate_count == 0 else "FAIL"

        return CheckData(
            name="Duplicate Rows",
            status=status,
            details={
                "duplicate_count": duplicate_count
            }
        )

    def check_basic_info(self) -> CheckData:
        """Basic dataset statistics."""
        rows, columns = self.df.shape

        return CheckData(
            name="Dataset Info",
            status="INFO",
            details={
                "row_count": int(rows),
                "column_count": int(columns),
                "columns": list(self.df.columns)
            }
        )


def results_to_dict(csv_path: str, results: List[CheckData]) -> Dict[str, Any]:
    """Convert results to a structured report."""
    return {
        "file": csv_path,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "summary": {
            "total_checks": len(results),
            "failed_checks": sum(1 for r in results if r.status == "FAIL")
        },
        "checks": [asdict(r) for r in results]
    }


def save_report(report: Dict[str, Any], output_dir: str = "reports") -> str:
    """Save JSON report."""
    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)

    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    filename = f"report_{ts}.json"
    out_path = output_dir_path / filename

    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    return str(out_path)


if __name__ == "__main__":
    # Example execution
    csv_file = "../sample-data/sales_data.csv"

    manager = CheckDataManager(csv_file)
    manager.load_data()
    manager.run_all_checks()

    report = results_to_dict(csv_file, manager.checks)
    output_path = save_report(report)

    print("Report saved to:", output_path)