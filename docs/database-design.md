# Database Design

## Overview

CampusReserve uses PostgreSQL to manage users, events,
reservations and idempotency records.

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ EVENTS : organizes
    USERS ||--o{ RESERVATIONS : makes
    EVENTS ||--o{ RESERVATIONS : contains
    USERS ||--o{ IDEMPOTENCY_KEYS : submits

    USERS {
        bigint user_id PK
        varchar full_name
        varchar email UK
        text password_hash
        varchar role
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    EVENTS {
        bigint event_id PK
        bigint organizer_id FK
        varchar title
        text description
        varchar category
        varchar location
        timestamptz start_time
        timestamptz end_time
        integer capacity
        integer reserved_count
        varchar status
        integer version
        timestamptz created_at
        timestamptz updated_at
    }

    RESERVATIONS {
        bigint reservation_id PK
        bigint user_id FK
        bigint event_id FK
        varchar status
        timestamptz expires_at
        timestamptz confirmed_at
        timestamptz cancelled_at
        timestamptz created_at
        timestamptz updated_at
    }

    IDEMPOTENCY_KEYS {
        bigint id PK
        bigint user_id FK
        varchar idempotency_key
        varchar operation
        varchar request_hash
        integer response_status
        jsonb response_body
        timestamptz created_at
        timestamptz expires_at
    }
```

## Relationships

- One organizer can create multiple events.
- One student can make multiple reservations.
- One event can have multiple reservations.
- Students and events have a many-to-many relationship
  through reservations.

## Database Constraints

- Unique user email addresses.
- Positive event capacity.
- Reserved count between zero and event capacity.
- Event end time must follow its start time.
- Only one active reservation per student per event.
- Unique idempotency keys within each user and operation.

## Reservation Status

- Held
- Confirmed
- Cancelled
- Expired

## Concurrency Strategies

The following strategies will be implemented and compared:

1. Pessimistic row locking.
2. Atomic conditional updates.
3. Optimistic locking.

The final approach will be selected using correctness
tests and measured performance benchmarks.