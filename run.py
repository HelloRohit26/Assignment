import argparse
import logging
import yaml
import pandas as pd
import numpy as np
import time
import json
import sys
import os

def setup_logging(log_file):
    """Configures the logging format and output file."""
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - INFO - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

def parse_args():
    """Parses command-line arguments."""
    parser = argparse.ArgumentParser(description="MLOps Technical Assessment Pipeline")
    parser.add_argument('--input', required=True, help="Path to the input data.csv")
    parser.add_argument('--config', required=True, help="Path to the config.yaml")
    parser.add_argument('--output', required=True, help="Path to output metrics.json")
    parser.add_argument('--log-file', dest='log_file', required=True, help="Path to the run.log")
    return parser.parse_args()

def write_error_and_exit(output_path, version, message):
    """Writes an error JSON and exits gracefully."""
    error_data = {
        "version": version,
        "status": "error",
        "error_message": message
    }
    with open(output_path, 'w') as f:
        json.dump(error_data, f, indent=4)
    logging.error(message)
    sys.exit(1)

def main():
    # Start the timer for the latency_ms metric
    start_time_ms = int(time.time() * 1000)
    args = parse_args()
    setup_logging(args.log_file)
    logging.info("Job started")

    version_str = "unknown" # Default before config is loaded

    # 1. Configuration Loading
    try:
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
        
        seed = config.get('seed')
        window = config.get('window')
        version_str = config.get('version', 'unknown')
        
        if seed is None or window is None or version_str == 'unknown':
            raise ValueError("Missing required fields in config.yaml")
            
        # Set the random seed
        np.random.seed(seed)
        logging.info(f"Config loaded: seed={seed}, window={window}, version={version_str}")
        
    except Exception as e:
        write_error_and_exit(args.output, version_str, f"Invalid configuration file structure: {str(e)}")

    # 2. Input Data Ingestion
    try:
        if not os.path.exists(args.input):
            raise FileNotFoundError("Missing input file.")
            
        if os.path.getsize(args.input) == 0:
            raise ValueError("Empty input file.")
            
        df = pd.read_csv(args.input)
        
        if 'close' not in df.columns:
            raise ValueError("Missing required columns in the dataset ('close').")
            
        logging.info(f"Data loaded: {len(df)} rows")
        
    except pd.errors.EmptyDataError:
        write_error_and_exit(args.output, version_str, "Invalid CSV file format.")
    except Exception as e:
        write_error_and_exit(args.output, version_str, str(e))

    # 3 & 4. Rolling Mean Computation and Signal Generation
    try:
        # Calculate a rolling mean on the close column using the specified window
        df['rolling_mean'] = df['close'].rolling(window=window).mean()
        logging.info(f"Rolling mean calculated with window={window}")

        # Signal Generation: 1 if close > rolling_mean, else 0
        # For initial rows where rolling_mean is NaN, the > comparison evaluates to False, assigning 0 as expected.
        df['signal'] = (df['close'] > df['rolling_mean']).astype(int)
        logging.info("Signals generated")

        # 5. Metrics Calculation
        rows_processed = len(df)
        signal_rate = df['signal'].mean()
        
        # Measure total execution time in milliseconds
        end_time_ms = int(time.time() * 1000)
        latency_ms = end_time_ms - start_time_ms
        
        logging.info(f"Metrics: signal_rate={signal_rate:.4f} rows_processed={rows_processed}")

        # 6. Expected Metrics Output (JSON)
        success_data = {
            "version": version_str,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": float(round(signal_rate, 4)),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }
        
        with open(args.output, 'w') as f:
            json.dump(success_data, f, indent=4)
            
        logging.info(f"Job completed successfully in {latency_ms}ms")
        
        # The container environment must print the final metrics to standard output (stdout)
        print(json.dumps(success_data, indent=4))
        
    except Exception as e:
        write_error_and_exit(args.output, version_str, f"Processing error: {str(e)}")

if __name__ == "__main__":
    main()