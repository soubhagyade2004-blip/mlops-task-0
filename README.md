# ML/MLOps Engineering Internship - Task 0

## Overview
Minimal deterministic MLOps batch job computing rolling trading signal.

## Local Execution

Install dependencies:
pip install -r requirements.txt

Run:
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Docker Execution

Build image:
docker build -t mlops-task .

Run container:
docker run --rm mlops-task

## Example Output

{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4989,
  "latency_ms": 43,
  "seed": 42,
  "status": "success"
}