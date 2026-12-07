import csv
import json
import os
import subprocess
import time
from pathlib import Path
from web3 import Web3

from baseline.centralized_baseline import CentralizedAchievementStore

BATCH_SIZES = [10, 25, 50]
RPC_URL = "http://127.0.0.1:8545"


def compile_contract_if_needed(project_root: Path) -> dict:
    artifact_path = (
        project_root / "artifacts/contracts/AchievementTracker.sol/AchievementTracker.json"
    )
    if not artifact_path.exists():
        subprocess.run(["npx", "hardhat", "compile"], cwd=project_root, check=True)
    return json.loads(artifact_path.read_text(encoding="utf-8"))


def run_centralized_batch(batch_size: int) -> dict:
    store = CentralizedAchievementStore(":memory:")
    latencies = []
    failures = 0

    batch_start = time.perf_counter()
    for i in range(batch_size):
        player = f"player_{i % 5}"
        challenge_id = 1000 + i
        try:
            res = store.complete_challenge(
                player=player,
                challenge_id=challenge_id,
                points=100,
                metadata_uri=f"ipfs://badge-{challenge_id}.json",
            )
            latencies.append(res["latency_ms"])
        except Exception:
            failures += 1
    total_sec = time.perf_counter() - batch_start
    store.close()

    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
    tps = (batch_size - failures) / total_sec if total_sec > 0 else 0.0
    fail_rate = (failures / batch_size) * 100.0

    return {
        "system": "Centralized_SQLite",
        "batch_size": batch_size,
        "avg_latency_ms": round(avg_latency, 3),
        "avg_gas": 0,
        "tps": round(tps, 2),
        "failure_rate_pct": round(fail_rate, 2),
    }


def run_blockchain_batch(w3: Web3, contract, sender: str, batch_size: int) -> dict:
    latencies = []
    gas_used_list = []
    failures = 0

    # Pre-generate deterministic test player addresses
    players = [
        Web3.to_checksum_address(f"0x000000000000000000000000000000000000000{idx + 1}")
        for idx in range(5)
    ]

    batch_start = time.perf_counter()
    for i in range(batch_size):
        player = players[i % 5]
        challenge_id = 5000 + i
        tx_start = time.perf_counter()
        try:
            tx_hash = contract.functions.completeChallenge(
                player, challenge_id, 100, f"ipfs://badge-{challenge_id}.json"
            ).transact({"from": sender})
            receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
            latencies.append((time.perf_counter() - tx_start) * 1000.0)
            gas_used_list.append(receipt["gasUsed"])
        except Exception:
            failures += 1
    total_sec = time.perf_counter() - batch_start

    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
    avg_gas = int(sum(gas_used_list) / len(gas_used_list)) if gas_used_list else 0
    tps = (batch_size - failures) / total_sec if total_sec > 0 else 0.0
    fail_rate = (failures / batch_size) * 100.0

    return {
        "system": "SmartContract_Hardhat",
        "batch_size": batch_size,
        "avg_latency_ms": round(avg_latency, 3),
        "avg_gas": avg_gas,
        "tps": round(tps, 2),
        "failure_rate_pct": round(fail_rate, 2),
    }


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    results_dir = project_root / "results"
    results_dir.mkdir(exist_ok=True)

    rows = []
    for size in BATCH_SIZES:
        rows.append(run_centralized_batch(size))

    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if w3.is_connected():
        artifact = compile_contract_if_needed(project_root)
        sender = w3.eth.accounts[0]
        AchievementFactory = w3.eth.contract(abi=artifact["abi"], bytecode=artifact["bytecode"])
        deploy_hash = AchievementFactory.constructor().transact({"from": sender})
        deploy_receipt = w3.eth.wait_for_transaction_receipt(deploy_hash)
        contract = w3.eth.contract(
            address=deploy_receipt["contractAddress"], abi=artifact["abi"]
        )

        for size in BATCH_SIZES:
            rows.append(run_blockchain_batch(w3, contract, sender, size))
    else:
        print(f"Warning: Could not connect to {RPC_URL}. Only centralized baseline recorded.")

    out_csv = results_dir / "benchmark_results.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "system",
                "batch_size",
                "avg_latency_ms",
                "avg_gas",
                "tps",
                "failure_rate_pct",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved results to {out_csv}")


if __name__ == "__main__":
    main()