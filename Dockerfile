FROM node:20-bookworm

RUN apt-get update && apt-get install -y python3 python3-pip && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY package.json requirements.txt ./
RUN npm install && pip3 install --no-cache-dir -r requirements.txt --break-system-packages

COPY . .
RUN npx hardhat compile

CMD ["bash", "-c", "npx hardhat node --hostname 127.0.0.1 & sleep 3 && PYTHONPATH=. python3 scripts/run_benchmark.py && python3 results/plot_results.py"]