from sample_documents import SAMPLE_TASK_CARDS
from validator import validate_batch

STATUS_ICON = {"PASS": "✅", "FAIL": "❌", "REVIEW": "⚠️ "}


def print_report(results):
    print("=" * 70)
    print("AIRCRAFT MAINTENANCE DOCUMENT VALIDATION REPORT")
    print("=" * 70)

    counts = {"PASS": 0, "FAIL": 0, "REVIEW": 0}

    for r in results:
        counts[r.status] += 1
        print(f"\n{STATUS_ICON[r.status]} {r.task_id} — {r.status}")
        if r.issues:
            for issue in r.issues:
                tag = "  ✗" if issue["severity"] == "ERROR" else "  ~"
                print(f"{tag} [{issue['severity']}] {issue['message']}")
        else:
            print("   No issues found.")

    print("\n" + "-" * 70)
    print(f"SUMMARY: {counts['PASS']} Passed | {counts['REVIEW']} Needs Review | {counts['FAIL']} Failed")
    print(f"Total task cards checked: {len(results)}")
    print("-" * 70)
    print("NOTE: This is an automated first-pass check. All FAIL/REVIEW items")
    print("must be verified by a certified maintenance inspector before sign-off.")


if __name__ == "__main__":
    results = validate_batch(SAMPLE_TASK_CARDS)
    print_report(results)
