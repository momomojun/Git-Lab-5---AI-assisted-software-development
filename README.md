# LLMOps Assignment 3: Deploying and Operating an LLM Service

This assignment builds on PromptOps and ModelOps by turning a lightweight Hugging Face model into a small, testable inference service.

## Objective

You will practice the operational lifecycle:

```text
Model -> Inference Application -> API -> Testing -> Container -> Health/Metrics
```

The goal is an understandable local service, not a production-scale platform. The instructor-selected model is configured as `sshleifer/tiny-gpt2` in `src/config.py`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

## Test-Driven Workflow

The starter repository contains real tests and incomplete functions marked `# TODO: STUDENT IMPLEMENT`. Run the tests first; they should fail meaningfully before the TODOs are completed.

```bash
make test
```

For each failure, find the related TODO, ask GitHub Copilot for help, implement and review the change, and run the tests again. Model tests use fakes so ordinary unit tests do not download or execute the Hugging Face model.

## Commands

```bash
make install
make test
make lint
make check
make run
make build
```

Run `make check` and `make build` before submitting. The Docker image can be started with:

```bash
docker run -p 8000:8000 llmops-assignment-3
```

## Local API Checks

With `make run` running in another terminal:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"The database connection is failing."}'
curl http://localhost:8000/metrics
```

## Assignment Tasks

Complete the TODOs in configuration, model loading and inference, service validation, FastAPI endpoints, request handling, and metrics. Load the model once at application lifetime rather than once per request. Keep model logic in `src/model.py`, application behavior in `src/service.py`, and HTTP concerns in `src/api.py`.

## Operational Analysis

Add your answers below after implementing the service:

1. **Why should the model be loaded once rather than for every request?**
   Loading reads the weights from disk (or downloads them) and builds the
   model in memory, which takes far longer than one inference. Doing it per
   request would add that cost to every call and multiply memory use under
   concurrent load. This service loads the model once in the FastAPI
   `lifespan` startup hook and keeps it in `src/model.py`'s module cache.
2. **Why is a health endpoint useful?**
   It gives load balancers, container orchestrators (for example Kubernetes
   liveness/readiness probes), and monitoring a cheap way to ask "is this
   instance up and ready?" without running inference. `/health` here also
   reports `model_loaded`, so a caller can tell a started process from one
   that is ready to serve.
3. **What should happen when inference fails?**
   The service should return a clear error status instead of crashing or
   hanging: 422 for bad input (empty, whitespace-only, too long) and 500
   for an unexpected model failure, with a generic message so internal
   details are not leaked. The failure is logged with its stack trace, and
   the request and its latency are still counted in the metrics.
4. **Why should application logic be separated from the API layer?**
   `src/model.py` owns the model, `src/service.py` owns validation and the
   response shape, and `src/api.py` only translates HTTP to function calls.
   Each layer can be tested on its own with fakes, the same logic could be
   reused from a CLI or a batch job, and the web framework could change
   without touching the model code.
5. **What metrics would you monitor in a real production LLM service?**
   Request rate, error rate by status code, latency percentiles (p50, p95,
   p99) and time to first token, input and output token counts, throughput
   (tokens per second), queue length and concurrency, CPU/GPU utilization
   and memory, model load time and restarts, and cost per request. Quality
   signals such as user feedback, refusal rate, and guardrail hits matter
   too.
6. **What limitations does this simple service have?**
   Metrics live in process memory, so they reset on restart, are not shared
   between workers, and only report an average (no percentiles). Inference
   is synchronous with no batching, timeout, rate limiting, or
   authentication. There is no request queue or GPU support, the response
   is not streamed, and `tiny-gpt2` is a test model whose output is not
   meaningful. The Docker image also downloads the model at startup instead
   of baking it in.

## Copilot Policy

GitHub Copilot may help with FastAPI, Pydantic, mocking, error handling, Docker, debugging, and Ruff. You remain responsible for understanding, reviewing, and testing the generated code.
