"""Mock OpenStack Nova driver.

Simulates VM lifecycle operations against a local SQLAlchemy database.
Can be replaced with a real ``openstacksdk`` driver without changing the
service or API layers.
"""

from sqlalchemy.orm import Session

from app.drivers.base import ComputeDriver
from app.models.vm import VM

VALID_TRANSITIONS: dict[str, dict[str, str]] = {
    "start": {"STOPPED": "ACTIVE"},
    "stop": {"ACTIVE": "STOPPED"},
    "reboot": {"ACTIVE": "REBOOTING"},
    "delete": {"ACTIVE": "DELETED", "STOPPED": "DELETED", "ERROR": "DELETED"},
}


class MockOpenStackDriver(ComputeDriver):
    def __init__(self, db: Session) -> None:
        self._db = db

    def create_server(self, name: str, flavor: str, image: str) -> dict:
        vm = VM(name=name, flavor=flavor, image=image, status="ACTIVE")
        self._db.add(vm)
        self._db.commit()
        self._db.refresh(vm)
        return self._to_dict(vm)

    def get_server(self, server_id: str) -> dict | None:
        vm = self._db.get(VM, server_id)
        if vm is None or vm.status == "DELETED":
            return None
        return self._to_dict(vm)

    def list_servers(self, status: str | None = None) -> list[dict]:
        query = self._db.query(VM).filter(VM.status != "DELETED")
        if status:
            query = query.filter(VM.status == status.upper())
        return [self._to_dict(vm) for vm in query.all()]

    def start_server(self, server_id: str) -> dict:
        return self._transition(server_id, "start")

    def stop_server(self, server_id: str) -> dict:
        return self._transition(server_id, "stop")

    def reboot_server(self, server_id: str) -> dict:
        self._transition(server_id, "reboot")
        vm = self._db.get(VM, server_id)
        vm.status = "ACTIVE"
        self._db.commit()
        self._db.refresh(vm)
        return self._to_dict(vm)

    def delete_server(self, server_id: str) -> dict:
        return self._transition(server_id, "delete")

    # -- internal helpers --

    def _transition(self, server_id: str, action: str) -> dict:
        vm = self._db.get(VM, server_id)
        if vm is None or vm.status == "DELETED":
            raise VMNotFoundError(server_id)

        allowed = VALID_TRANSITIONS.get(action, {})
        new_status = allowed.get(vm.status)
        if new_status is None:
            raise InvalidStateTransitionError(vm.status, action)

        vm.status = new_status
        self._db.commit()
        self._db.refresh(vm)
        return self._to_dict(vm)

    @staticmethod
    def _to_dict(vm: VM) -> dict:
        return {
            "id": vm.id,
            "name": vm.name,
            "flavor": vm.flavor,
            "image": vm.image,
            "status": vm.status,
            "created_at": vm.created_at,
            "updated_at": vm.updated_at,
        }


class VMNotFoundError(Exception):
    def __init__(self, vm_id: str) -> None:
        self.vm_id = vm_id
        super().__init__(f"VM {vm_id} not found")


class InvalidStateTransitionError(Exception):
    def __init__(self, current_status: str, action: str) -> None:
        self.current_status = current_status
        self.action = action
        super().__init__(f"Cannot {action} a VM in {current_status} state")
