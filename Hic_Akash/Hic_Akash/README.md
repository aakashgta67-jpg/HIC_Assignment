# OpenStack VM Lifecycle Management API

A REST API that manages OpenStack virtual machine lifecycle operations — create, start, stop, reboot, and delete VMs through a clean, versioned HTTP interface.

Built with **FastAPI**, **SQLAlchemy**, and a pluggable driver architecture that simulates OpenStack Nova for the proof-of-concept while allowing a real `openstacksdk` backend to be swapped in without changing any application code.

## Quick Start

### Option 1: Docker (recommended)

```bash
docker compose up --build
```

The API is available at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

### Option 2: Local

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API Endpoints

All endpoints are prefixed with `/api/v1/vms`.

| Method   | Endpoint                | Description              |
|----------|-------------------------|--------------------------|
| `POST`   | `/api/v1/vms`           | Create a new VM          |
| `GET`    | `/api/v1/vms`           | List all VMs             |
| `GET`    | `/api/v1/vms/{vm_id}`   | Get VM details           |
| `POST`   | `/api/v1/vms/{vm_id}/start`  | Start a stopped VM  |
| `POST`   | `/api/v1/vms/{vm_id}/stop`   | Stop a running VM   |
| `POST`   | `/api/v1/vms/{vm_id}/reboot` | Reboot a VM         |
| `DELETE` | `/api/v1/vms/{vm_id}`   | Delete (terminate) a VM  |

## Usage Examples

### Create a VM

```bash
curl -X POST http://localhost:8000/api/v1/vms \
  -H "Content-Type: application/json" \
  -d '{"name": "web-server-01", "flavor": "m1.small", "image": "ubuntu-22.04"}'
```

Response (201):
```json
{
  "id": "a1b2c3d4-...",
  "name": "web-server-01",
  "flavor": "m1.small",
  "image": "ubuntu-22.04",
  "status": "ACTIVE",
  "created_at": "2026-04-13T12:00:00Z",
  "updated_at": "2026-04-13T12:00:00Z"
}
```

### List all VMs (with optional status filter)

```bash
curl http://localhost:8000/api/v1/vms
curl http://localhost:8000/api/v1/vms?status=ACTIVE
```

### Stop a VM

```bash
curl -X POST http://localhost:8000/api/v1/vms/{vm_id}/stop
```

### Start a stopped VM

```bash
curl -X POST http://localhost:8000/api/v1/vms/{vm_id}/start
```

### Reboot a VM

```bash
curl -X POST http://localhost:8000/api/v1/vms/{vm_id}/reboot
```

### Delete a VM

```bash
curl -X DELETE http://localhost:8000/api/v1/vms/{vm_id}
```

## VM State Machine

VMs follow a strict state machine. Invalid transitions return `409 Conflict`.

```
                  POST /vms
                     │
                     ▼
    ┌──────────── BUILDING ────────────┐
    │                                  │
    ▼                                  ▼
  ACTIVE ◄──── POST /start ──── STOPPED
    │                               │
    ├──── POST /stop ──────────────►│
    │                               │
    ├──── POST /reboot ──► REBOOTING ──► ACTIVE
    │                               │
    ├──── DELETE ──────────► DELETED │
    │                               │
    └───────────────────────── DELETE ──► DELETED
```

## Project Structure

```
├── app/
│   ├── main.py                 # FastAPI app + startup
│   ├── config.py               # Pydantic settings
│   ├── database.py             # SQLAlchemy engine + session
│   ├── models/vm.py            # ORM model
│   ├── schemas/vm.py           # Request/response schemas
│   ├── api/v1/vms.py           # Route handlers
│   ├── services/vm_service.py  # Business logic
│   └── drivers/
│       ├── base.py             # Abstract ComputeDriver
│       └── mock_openstack.py   # Mock Nova driver
├── tests/
│   ├── conftest.py             # Fixtures (in-memory DB)
│   ├── test_api.py             # API integration tests
│   └── test_vm_service.py      # Service unit tests
├── docs/architecture.md        # Design writeup
├── Dockerfile                  # Multi-stage build
├── docker-compose.yml          # One-command setup
├── .github/workflows/ci.yml   # GitHub Actions CI
└── requirements.txt
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --tb=short
```

28 tests covering:
- VM creation (success, validation errors)
- Listing and filtering
- Full lifecycle transitions (start, stop, reboot, delete)
- Error cases (404 not found, 409 invalid state transition)

## Design Decisions

See [docs/architecture.md](docs/architecture.md) for a detailed writeup. Key highlights:

- **Driver Pattern**: Abstract `ComputeDriver` interface with a mock implementation. Real OpenStack can be plugged in by implementing the same interface.
- **State Machine Enforcement**: Only valid state transitions are allowed; the driver validates every action.
- **API Versioning**: All routes under `/api/v1/` to support future breaking changes.
- **Separation of Concerns**: Routes → Service → Driver → Database, each layer testable in isolation.

## Roadmap / Future Work

- [ ] **Real OpenStack integration** via `openstacksdk` driver
- [ ] **Authentication & authorization** (API key or OAuth2)
- [ ] **Pagination** for list endpoints
- [ ] **Async task queue** (Celery/Redis) for long-running operations
- [ ] **WebSocket notifications** for VM state change events
- [ ] **PostgreSQL** for production persistence
- [ ] **Terraform provider** wrapping this API
- [ ] **Prometheus metrics** endpoint for observability
- [ ] **Rate limiting** and request throttling
