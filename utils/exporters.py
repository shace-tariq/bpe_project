import csv
import pandas as pd

def export_csv(results, path):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["File", "Metric", "Value"])

        for file, metrics in results.items():
            for k, v in metrics.items():
                writer.writerow([file, k, v])


def export_excel(results, path):
    rows = []
    for file, metrics in results.items():
        for k, v in metrics.items():
            rows.append({"File": file, "Metric": k, "Value": v})

    df = pd.DataFrame(rows)
    df.to_excel(path, index=False)
