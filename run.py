import argparse
import pandas as pd
import numpy as np
import yaml
import json
import logging
import time
import os
import sys


def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError("Configuration file not found")

    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
    except Exception:
        raise ValueError("Invalid configuration file")

    if not isinstance(config, dict) or not all(k in config for k in ["seed", "window", "version"]):
        raise ValueError("Invalid configuration structure")

    return config


def load_data(input_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError("Input CSV file not found")

    try:
        # Handle quoted full-line CSV
        df = pd.read_csv(
            input_path,
            sep=",",
            quotechar='"',
            engine="python"
        )

        df.columns = df.columns.str.strip().str.lower()

    except Exception as e:
        raise ValueError(f"Invalid CSV format: {str(e)}")

    if df.empty:
        raise ValueError("Input file is empty")

    if "close" not in df.columns:
        raise ValueError(f"Missing required 'close' column. Found columns: {list(df.columns)}")

    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)
    args = parser.parse_args()

    start_time = time.time()

    try:
        setup_logging(args.log_file)
        logging.info("Job started")

        # Load config
        config = load_config(args.config)
        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        np.random.seed(seed)

        # Load data
        df = load_data(args.input)
        logging.info(f"Data loaded: {len(df)} rows")

        # Rolling mean
        df["rolling_mean"] = df["close"].rolling(window=window).mean()
        logging.info(f"Rolling mean calculated with window={window}")

        # Signal generation
        df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)
        logging.info("Signals generated")

        rows_processed = len(df)
        signal_rate = df["signal"].mean()

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        # Write output JSON
        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=4)

        logging.info(f"Metrics: signal_rate={signal_rate}, rows_processed={rows_processed}")
        logging.info(f"Job completed successfully in {latency_ms}ms")

        # Print to stdout (Docker requirement)
        print(json.dumps(metrics, indent=4))
        sys.exit(0)

    except Exception as e:
        error_output = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        try:
            with open(args.output, "w") as f:
                json.dump(error_output, f, indent=4)
        except Exception:
            pass

        logging.error(f"Error occurred: {str(e)}")
        print(json.dumps(error_output, indent=4))
        sys.exit(1)


if __name__ == "__main__":
    main()