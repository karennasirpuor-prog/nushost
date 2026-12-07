# NusHost

NusHost is the Node.js starter runtime for the Nus Chat hosting experiment.

## Requirements

- Node.js 20 or newer

## Run locally

```bash
npm start
```

The server listens on the port provided by the hosting platform (or port 3000 locally).

## Endpoints

- `GET /` — service information
- `GET /health` — health check

## Important hosting note

This repository contains application code, not physical/cloud compute capacity. GitHub repositories and GitHub Actions do not provide a permanently running server. To make this service reachable 24/7, it must be deployed to an external hosting provider or virtual machine that allows long-running Node.js processes.

No Python is used in this starter project. Do not commit passwords, private SSH keys, API tokens, or other secrets to this repository.
