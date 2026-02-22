<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9"/>
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
  <img src="https://img.shields.io/badge/Pandas-Data%20Processing-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas"/>
  <img src="https://img.shields.io/badge/NumPy-Scientific-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy"/>
  <img src="https://img.shields.io/badge/Status-Production%20Ready-brightgreen?style=for-the-badge" alt="Status"/>
</p>

<h1 align="center">🚀 MLOps Technical Assessment Pipeline</h1>

<p align="center">
  <strong>A containerized, production-grade data processing pipeline for financial signal generation and metrics computation.</strong>
</p>

<p align="center">
  <em>Built with reproducibility, observability, and graceful error handling at its core.</em>
</p>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Pipeline Stages](#-pipeline-stages)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Configuration](#%EF%B8%8F-configuration)
- [Input Data Format](#-input-data-format)
- [Output Format](#-output-format)
- [Error Handling](#-error-handling)
- [Logging](#-logging)
- [Running with Docker](#-running-with-docker)
- [Running Locally](#-running-locally)
- [Example Run](#-example-run)
- [Tech Stack](#-tech-stack)

---

## 🔍 Overview

The **MLOps Technical Assessment Pipeline** is a self-contained, Dockerized Python application designed to:

1. **Ingest** time-series financial data (CSV with a `close` column)
2. **Compute** a configurable rolling mean over the closing prices
3. **Generate** binary trading signals (`1` = buy, `0` = hold)
4. **Output** structured performance metrics in JSON format
5. **Log** every step for full auditability and traceability

The pipeline is designed with **MLOps best practices** in mind — deterministic execution via seeded randomness, YAML-based configuration, structured logging, and containerized deployment.

---

## 🏗 Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        DOCKER CONTAINER                         │
│  ┌────────────┐   ┌────────────┐   ┌──────────────────────────┐ │
│  │            │   │            │   │                          │ │
│  │ config.yaml│──▶│   run.py   │──▶│  metrics.json (output)   │ │
│  │            │   │            │   │                          │ │
│  └────────────┘   │  ┌──────┐  │   └──────────────────────────┘ │
│                   │  │Pandas│  │                                │
│  ┌────────────┐   │  │NumPy │  │   ┌──────────────────────────┐ │
│  │            │   │  │YAML  │  │   │                          │ │
│  │  data.csv  │──▶│  └──────┘  │──▶│    run.log (audit log)   │ │
│  │            │   │            │   │                          │ │
│  └────────────┘   └────────────┘   └──────────────────────────┘ │
│                         │                                       │
│                         ▼                                       │
│                   ┌───────────┐                                  │
│                   │  stdout   │  (JSON metrics printed)          │
│                   └───────────┘                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## ⚙ Pipeline Stages

The pipeline executes **6 sequential stages**, each with built-in validation:

| Stage | Description | Key Action |
|:-----:|-------------|------------|
| **1** | 🔧 **Configuration Loading** | Reads `config.yaml`, extracts `seed`, `window`, and `version`. Sets the NumPy random seed for reproducibility. |
| **2** | 📥 **Data Ingestion** | Validates file existence, non-emptiness, CSV format, and presence of required `close` column. |
| **3** | 📊 **Rolling Mean Computation** | Calculates a rolling mean on the `close` column using the configured `window` size. |
| **4** | 📡 **Signal Generation** | Generates binary signals: `1` when `close > rolling_mean`, `0` otherwise. NaN rows default to `0`. |
| **5** | 📐 **Metrics Calculation** | Computes `signal_rate`, `rows_processed`, and `latency_ms` (end-to-end execution time). |
| **6** | 💾 **Output & Reporting** | Writes structured JSON to the output file and prints it to `stdout` for container orchestrators. |

---

## 📁 Project Structure

```
Assignment_Project/
│
├── 📄 run.py              # Main pipeline script (entry point)
├── 📄 config.yaml          # Pipeline configuration (seed, window, version)
├── 📄 requirements.txt     # Python dependencies
├── 🐳 Dockerfile           # Container build instructions
├── 📄 data.csv             # Input dataset (user-provided)
└── 📄 README.md            # You are here ✨
```

---

## 📋 Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| **Python** | 3.9+ | Runtime environment |
| **Docker** | 20.10+ | Containerized execution |
| **pip** | Latest | Package management |

---

## ⚡ Quick Start

### 🐳 One-Command Docker Run

```bash
# Build the image
docker build -t mlops-pipeline .

# Run the pipeline
docker run --rm mlops-pipeline
```

That's it! The pipeline will execute, process the data, and print the metrics JSON to your terminal.

---

## 🛠️ Configuration

The pipeline is configured via **`config.yaml`**:

```yaml
seed: 42          # Random seed for reproducibility
window: 5         # Rolling mean window size
version: "v1"     # Pipeline version identifier
```

| Parameter | Type | Required | Description |
|-----------|------|:--------:|-------------|
| `seed` | `int` | ✅ | NumPy random seed — ensures deterministic results across runs |
| `window` | `int` | ✅ | Number of periods for the rolling mean calculation |
| `version` | `string` | ✅ | Semantic version tag included in all output metrics |

> **💡 Tip:** Changing the `window` size affects how sensitive the signal generation is. A smaller window reacts faster to price changes; a larger window smooths out noise.

---

## 📥 Input Data Format

The pipeline expects a **CSV file** with at minimum a `close` column:

```csv
date,open,high,low,close,volume
2024-01-01,100.0,105.0,99.0,103.5,1000000
2024-01-02,103.5,108.0,102.0,107.2,1200000
2024-01-03,107.2,107.5,101.0,102.8,950000
...
```

| Column | Required | Description |
|--------|:--------:|-------------|
| `close` | ✅ | Closing price — used for rolling mean and signal generation |
| All others | ❌ | Optional; ignored by the pipeline |

---

## 📤 Output Format

### ✅ Success Response (`metrics.json`)

```json
{
    "version": "v1",
    "rows_processed": 1000,
    "metric": "signal_rate",
    "value": 0.5210,
    "latency_ms": 42,
    "seed": 42,
    "status": "success"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `version` | `string` | Pipeline version from config |
| `rows_processed` | `int` | Total number of data rows processed |
| `metric` | `string` | Name of the primary metric (`signal_rate`) |
| `value` | `float` | Ratio of buy signals to total rows (0.0 – 1.0) |
| `latency_ms` | `int` | Total pipeline execution time in milliseconds |
| `seed` | `int` | Random seed used for the run |
| `status` | `string` | `"success"` or `"error"` |

### ❌ Error Response

```json
{
    "version": "v1",
    "status": "error",
    "error_message": "Missing required columns in the dataset ('close')."
}
```

---

## 🛡 Error Handling

The pipeline handles errors **gracefully** — every failure produces a valid JSON output and a log entry:

| Scenario | Behavior |
|----------|----------|
| Missing config fields | Writes error JSON → exits with code `1` |
| Input file not found | Writes error JSON → exits with code `1` |
| Empty input file | Writes error JSON → exits with code `1` |
| Invalid CSV format | Writes error JSON → exits with code `1` |
| Missing `close` column | Writes error JSON → exits with code `1` |
| Processing exception | Writes error JSON → exits with code `1` |

> **🔑 Key Design Decision:** The pipeline *never* crashes silently. Every error path produces a structured JSON output, making it safe for automated orchestration systems (Airflow, Prefect, Kubernetes Jobs, etc.) to parse and react to failures.

---

## 📝 Logging

All logs are written to the specified `run.log` file with structured timestamps:

```
2026-02-22 19:45:00 - INFO - Job started
2026-02-22 19:45:00 - INFO - Config loaded: seed=42, window=5, version=v1
2026-02-22 19:45:00 - INFO - Data loaded: 1000 rows
2026-02-22 19:45:00 - INFO - Rolling mean calculated with window=5
2026-02-22 19:45:00 - INFO - Signals generated
2026-02-22 19:45:00 - INFO - Metrics: signal_rate=0.5210 rows_processed=1000
2026-02-22 19:45:00 - INFO - Job completed successfully in 42ms
```

---

## 🐳 Running with Docker

### Build the Image

```bash
docker build -t mlops-pipeline .
```

### Run the Container

```bash
docker run --rm mlops-pipeline
```

### Run with Custom Data (Volume Mount)

```bash
# Mount your own data file into the container
docker run --rm \
  -v /path/to/your/data.csv:/app/data.csv \
  -v /path/to/your/config.yaml:/app/config.yaml \
  mlops-pipeline
```

### Extract Output Files

```bash
# Run and copy output files from the container
docker run --name mlops-run mlops-pipeline

# Copy metrics and logs to your local machine
docker cp mlops-run:/app/metrics.json ./metrics.json
docker cp mlops-run:/app/run.log ./run.log

# Cleanup
docker rm mlops-run
```

---

## 💻 Running Locally

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Pipeline

```bash
python run.py \
  --input data.csv \
  --config config.yaml \
  --output metrics.json \
  --log-file run.log
```

### CLI Arguments

| Argument | Required | Description |
|----------|:--------:|-------------|
| `--input` | ✅ | Path to the input CSV data file |
| `--config` | ✅ | Path to the YAML configuration file |
| `--output` | ✅ | Path for the output metrics JSON file |
| `--log-file` | ✅ | Path for the execution log file |

---

## 🎯 Example Run

```bash
$ python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

{
    "version": "v1",
    "rows_processed": 500,
    "metric": "signal_rate",
    "value": 0.4820,
    "latency_ms": 35,
    "seed": 42,
    "status": "success"
}
```

---

## 🧰 Tech Stack

<table>
  <tr>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="40"/><br/><strong>Python 3.9</strong></td>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg" width="40"/><br/><strong>Docker</strong></td>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/pandas/pandas-original.svg" width="40"/><br/><strong>Pandas</strong></td>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/numpy/numpy-original.svg" width="40"/><br/><strong>NumPy</strong></td>
  </tr>
</table>

| Technology | Purpose |
|------------|---------|
| **Python 3.9** | Core runtime & data processing |
| **Pandas** | DataFrame operations, CSV parsing, rolling computations |
| **NumPy** | Random seed management for reproducibility |
| **PyYAML** | Configuration file parsing |
| **Docker** | Containerization & reproducible deployment |
| **argparse** | CLI argument parsing |
| **logging** | Structured audit trail |

---

## 📄 License

This project is part of an **MLOps Technical Assessment**. All rights reserved.

---

<p align="center">
  <strong>Built with ❤️ for MLOps excellence</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Made%20with-Python-1f425f?style=flat-square&logo=python" alt="Made with Python"/>
  <img src="https://img.shields.io/badge/Containerized-Docker-blue?style=flat-square&logo=docker" alt="Docker"/>
  <img src="https://img.shields.io/badge/Config-YAML-red?style=flat-square" alt="YAML"/>
</p>
