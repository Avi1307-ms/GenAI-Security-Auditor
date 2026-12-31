import json
import sys
from collections import Counter


def load_findings(path: str) -> list[dict]:
    """Read a Trivy JSON report and return a flat list of vulnerabilities."""
    with open(path, encoding="utf-8") as f:
        report = json.load(f)

    findings = []
    # "Results" or "Vulnerabilities" can be missing when nothing was found
    for result in report.get("Results") or []:
        for vuln in result.get("Vulnerabilities") or []:
            findings.append(
                {
                    "target": result.get("Target", "unknown"),
                    "id": vuln.get("VulnerabilityID"),
                    "package": vuln.get("PkgName"),
                    "installed": vuln.get("InstalledVersion"),
                    "fixed": vuln.get("FixedVersion") or "no fix available",
                    "severity": vuln.get("Severity", "UNKNOWN"),
                    "title": vuln.get("Title", ""),
                }
            )
    return findings


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python summarize_trivy.py <trivy-results.json>")
        sys.exit(2)

    findings = load_findings(sys.argv[1])
    if not findings:
        print("No HIGH/CRITICAL vulnerabilities found.")
        return

    counts = Counter(f["severity"] for f in findings)
    summary = ", ".join(f"{n} {sev}" for sev, n in counts.items())
    print(f"Found {len(findings)} vulnerabilities: {summary}")
    for f in findings:
        print(
            f"- [{f['severity']}] {f['package']} {f['installed']} "
            f"({f['id']}): fix -> {f['fixed']}"
        )


if __name__ == "__main__":
    main()