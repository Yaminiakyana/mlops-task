# MLOps Technical Assessment

## Overview

This project implements a minimal MLOps-style batch processing pipeline in Python.

The application:

- Loads configuration from a YAML file
- Reads OHLCV market data from a CSV file
- Computes a rolling mean on the `close` column
- Generates a binary trading signal
- Produces structured metrics in JSON format
- Generates detailed execution logs
- Runs locally and inside Docker

---


## Local Run Instructions

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the application

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

This command will:

- Load configuration from `config.yaml`
- Read `data.csv`
- Compute the rolling mean
- Generate binary signals
- Create `metrics.json`
- Generate `run.log`

---

## Docker Build and Run

### Build the Docker image

```bash
docker build -t mlops-task .
```

### Run the Docker container

```bash
docker run --rm mlops-task
```

The container will execute the application, generate `metrics.json` and `run.log`, print the final metrics JSON to stdout, and exit successfully.

---

## Example `metrics.json`

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 11,
    "seed": 42,
    "status": "success"
}
```