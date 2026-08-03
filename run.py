import argparse
import json
import logging
import sys
import time

import numpy as np
import pandas as pd
import yaml


def setup_logger(log_file):
    """Configure logging."""
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        force=True,
    )


def load_config(config_path):
    """Load and validate YAML configuration."""

    with open(config_path, "r") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid config structure.")

    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing required config field: {field}")

    return config


def load_dataset(input_path):
    """Load and validate dataset."""

    try:
        df = pd.read_csv(input_path)

    except FileNotFoundError:
        raise FileNotFoundError("Input file not found.")

    except pd.errors.EmptyDataError:
        raise ValueError("Input CSV file is empty.")

    except pd.errors.ParserError:
        raise ValueError("Invalid CSV format.")

    if df.empty:
        raise ValueError("Dataset contains no rows.")

    if "close" not in df.columns:
        raise ValueError("Required column 'close' is missing.")

    return df


def process_data(df, window):
    """Compute rolling mean and binary signal."""

    logging.info("Computing rolling mean...")

    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    logging.info("Generating signals...")

    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

    logging.info("Processing completed.")

    return df


def write_metrics(output_path, metrics):
    """Write metrics JSON."""

    with open(output_path, "w") as file:
        json.dump(metrics, file, indent=4)


def main():
    parser = argparse.ArgumentParser(description="MLOps Technical Assessment")

    parser.add_argument("--input", required=True, help="Path to input CSV")
    parser.add_argument("--config", required=True, help="Path to config YAML")
    parser.add_argument("--output", required=True, help="Output metrics JSON")
    parser.add_argument("--log-file", required=True, help="Log file")

    args = parser.parse_args()

    setup_logger(args.log_file)

    logging.info("Job Started")

    start_time = time.perf_counter()

    try:
        # Load config
        config = load_config(args.config)

        np.random.seed(config["seed"])

        logging.info(
            f"Configuration Loaded | Seed={config['seed']} | Window={config['window']} | Version={config['version']}"
        )

        # Load dataset
        df = load_dataset(args.input)

        logging.info(f"Rows Loaded: {len(df)}")

        # Process data
        df = process_data(df, config["window"])

        rows_processed = len(df)
        signal_rate = float(df["signal"].mean())

        latency_ms = int((time.perf_counter() - start_time) * 1000)

        metrics = {
            "version": config["version"],
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": config["seed"],
            "status": "success",
        }

        write_metrics(args.output, metrics)

        logging.info(f"Metrics: {metrics}")
        logging.info("Job Status: SUCCESS")
        logging.info("Job Ended")

        # Print final metrics to stdout
        print(json.dumps(metrics, indent=4))

        sys.exit(0)

    except Exception as e:
        logging.exception("Job failed.")

        version = "unknown"

        try:
            version = config.get("version", "unknown")
        except Exception:
            pass

        error_metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e),
        }

        write_metrics(args.output, error_metrics)

        logging.info("Job Status: ERROR")
        logging.info("Job Ended")

        print(json.dumps(error_metrics, indent=4))

        sys.exit(1)


if __name__ == "__main__":
    main()