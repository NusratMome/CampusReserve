# REST API Design

## Overview

CampusReserve uses REST APIs built with FastAPI.
Requests and responses primarily use JSON.

Base URL: /api/v1

## Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | /auth/register | Register student |
| POST | /auth/login | Authenticate user |
| GET | /users/me | View current user |

## Events

| Method | Endpoint | Description |
|---|---|---|
| GET | /events | Search and list events |
| GET | /events/{id} | Retrieve event details |
| POST | /events | Create event |
| PATCH | /events/{id} | Update event |
| POST | /events/{id}/cancel | Cancel event |
| GET | /events/{id}/reservations | View attendees |

## Reservations

| Method | Endpoint | Description |
|---|---|---|
| POST | /reservations | Create reservation or hold |
| GET | /reservations/me | View personal reservations |
| GET | /reservations/{id} | View reservation details |
| POST | /reservations/{id}/confirm | Confirm reservation |
| POST | /reservations/{id}/cancel | Cancel reservation |

## Administration

| Method | Endpoint | Description |
|---|---|---|
| GET | /admin/users | List users |
| PATCH | /admin/users/{id} | Manage user accounts |

## System Endpoints

These endpoints are outside the /api/v1 prefix.

| Method | Endpoint | Description |
|---|---|---|
| GET | /health/live | Liveness check |
| GET | /health/ready | Readiness check |
| GET | /metrics | Prometheus metrics |

## Security

- JWT-based authentication.
- Role-based access control.
- Identity derived from authenticated requests.
- Input validation using Pydantic.
- Restricted access to monitoring metrics.

## Reliability

- Database transactions for reservations.
- Idempotency keys for safe request retries.
- Consistent HTTP status codes.
- Structured error responses.

## HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 409 | Conflict |
| 422 | Unprocessable Content |
| 429 | Too Many Requests |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

## Status

This document describes the planned API.
Endpoints will be implemented and tested incrementally.