# System Architecture

## Overview

CampusReserve follows a modular monolith architecture
with multiple load-balanced backend instances.

## Architecture Diagram

```mermaid
flowchart TD
    U[Students / Organizers / Admins] --> F[Frontend]
    F --> N[Nginx Load Balancer]

    N --> A1[FastAPI Instance 1]
    N --> A2[FastAPI Instance 2]
    N --> A3[FastAPI Instance 3]

    A1 --> DB[(PostgreSQL)]
    A2 --> DB
    A3 --> DB

    W[Background Worker] <--> DB

    P[Prometheus] -. Scrapes .-> A1
    P -. Scrapes .-> A2
    P -. Scrapes .-> A3
    G[Grafana] --> P
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Frontend | User interface |
| Nginx | Request distribution |
| FastAPI | REST APIs and business logic |
| PostgreSQL | Data storage and transactions |
| Background Worker | Release expired seat holds |
| Docker Compose | Container management |
| Prometheus | Metrics collection |
| Grafana | System monitoring dashboards |
| GitHub Actions | Automated testing and CI/CD |

## Design Decisions

- Modular monolith instead of microservices.
- Stateless API instances for horizontal scaling.
- Shared PostgreSQL database for data consistency.
- Database transactions to prevent overbooking.
- Idempotency keys to support safe request retries.

## Limitations

- PostgreSQL is initially a single point of failure.
- Single-machine deployment does not provide
  machine-level fault tolerance.
- Scalability claims require measured benchmark results.