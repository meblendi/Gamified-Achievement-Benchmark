from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def main() -> None:
    results_dir = Path(__file__).resolve().parent
    csv_path = results_dir / "benchmark_results.csv"
    df = pd.read_csv(csv_path)

    # 1. Average Latency vs. Batch Size
    plt.figure(figsize=(7, 4.5))
    for system, grp in df.groupby("system"):
        plt.plot(grp["batch_size"], grp["avg_latency_ms"], marker="o", label=system)
    plt.title("Average Confirmation / Execution Latency vs. Batch Size")
    plt.xlabel("Batch Size (Requests)")
    plt.ylabel("Average Latency (ms)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(results_dir / "latency_comparison.png", dpi=200)
    plt.close()

    # 2. Throughput (TPS) vs. Batch Size
    plt.figure(figsize=(7, 4.5))
    for system, grp in df.groupby("system"):
        plt.plot(grp["batch_size"], grp["tps"], marker="s", label=system)
    plt.title("Throughput (TPS) vs. Batch Size")
    plt.xlabel("Batch Size (Requests)")
    plt.ylabel("Throughput (TPS)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(results_dir / "tps_comparison.png", dpi=200)
    plt.close()

    print("Generated charts in results/")


if __name__ == "__main__":
    main()