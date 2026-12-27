# ADR 001: Technology and Architecture Selection

## Status

Accepted

## Context

CampusReserve requires a reliable backend that supports
concurrent reservations, horizontal scaling, secure access
and automated testing without unnecessary complexity.

## Decisions

| Decision | Reason | Trade-off |
|---|---|---|
| FastAPI | API validation and automatic documentation | Requires assembling authentication components |
| PostgreSQL | Transactions, constraints and concurrency control | Requires schema migrations |
| SQLAlchemy and Alembic | Organized database access and migrations | Additional abstraction |
| Modular monolith | Simpler development and deployment | Limited independent module scaling |
| HTML, CSS and JavaScript | Keeps focus on backend engineering | Less frontend abstraction |
| Docker Compose | Consistent multi-container environment | Limited multi-machine orchestration |
| Nginx | Reverse proxy and load balancing | Additional configuration |
| Python background worker | Simple seat hold expiration | Requires failure and concurrency handling |
| Prometheus and Grafana | System observability | Additional infrastructure |
| GitHub Actions | Automated testing and CI/CD | Requires workflow maintenance |

## Alternatives Considered

- Django and Flask
- MySQL and MongoDB
- Microservices
- React
- Kubernetes
- Redis and Celery

## Consequences

The selected architecture prioritizes correctness,
maintainability and measurable performance.

Additional technologies will be introduced only when
supported by actual project requirements.

The initial shared database remains a single point
of failure.