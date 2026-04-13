from sqlalchemy.orm import Session

from app.drivers.mock_openstack import (
    InvalidStateTransitionError,
    MockOpenStackDriver,
    VMNotFoundError,
)


class VMService:
    def __init__(self, db: Session) -> None:
        self._driver = MockOpenStackDriver(db)

    def create_vm(self, name: str, flavor: str, image: str) -> dict:
        return self._driver.create_server(name, flavor, image)

    def list_vms(self, status: str | None = None) -> list[dict]:
        return self._driver.list_servers(status)

    def get_vm(self, vm_id: str) -> dict:
        vm = self._driver.get_server(vm_id)
        if vm is None:
            raise VMNotFoundError(vm_id)
        return vm

    def start_vm(self, vm_id: str) -> dict:
        return self._driver.start_server(vm_id)

    def stop_vm(self, vm_id: str) -> dict:
        return self._driver.stop_server(vm_id)

    def reboot_vm(self, vm_id: str) -> dict:
        return self._driver.reboot_server(vm_id)

    def delete_vm(self, vm_id: str) -> dict:
        return self._driver.delete_server(vm_id)


__all__ = ["VMService", "VMNotFoundError", "InvalidStateTransitionError"]
