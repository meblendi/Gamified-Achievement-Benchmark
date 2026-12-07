# Lightweight Smart-Contract-Based Gamification and Achievement System

Reproducible classroom benchmark comparing a Solidity smart contract (`AchievementTracker.sol`) against a centralized `SQLite` baseline across latency, gas cost, throughput (TPS), and failure rate for batch sizes `10`, `25`, and `50`.

## Quick Start (Local)

### 1. Install Dependencies

Install Node.js dependencies:

```bash
npm install
```

Create and activate a Python virtual environment:

```bash
py -3.12 -m venv venv
venv\Scripts\activate
```

Upgrade pip and install Python dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Run Smart Contract Tests

Run the Hardhat test suite:

```bash
npx hardhat test
```

### 3. Start the Local Hardhat Node

Open a terminal (Terminal 1) and start the local Hardhat blockchain node:

```bash
npx hardhat node
```

Keep this terminal running while executing the benchmark.

### 4. Run the Benchmark

Open a second terminal (Terminal 2), activate the Python virtual environment if it is not already active:

```bash
venv\Scripts\activate
```

Set the Python module search path:

```cmd
set PYTHONPATH=.
```

Run the benchmark:

```bash
python scripts\run_benchmark.py
```

### 5. Generate Benchmark Charts

After the benchmark completes, generate the comparison charts:

```bash
python results\plot_results.py
```

The generated charts are saved in the `results/` directory:

- `latency_comparison.png` – Average confirmation/execution latency vs. batch size.
- `tps_comparison.png` – Throughput (TPS) vs. batch size.

The benchmark results are stored in:

- `results/benchmark_results.csv`

## Notes

- Make sure the local Hardhat node is running before starting the benchmark.
- Run the benchmark from the project root directory.
- Use a separate terminal for the Hardhat node and Python benchmark.
- The Python virtual environment (`venv/`) and Node.js dependencies (`node_modules/`) are excluded from version control.
- Benchmark results and generated charts are stored in the `results/` directory.