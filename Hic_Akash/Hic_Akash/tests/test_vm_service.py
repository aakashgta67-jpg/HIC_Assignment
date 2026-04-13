"""Unit tests for VMService business logic."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.drivers.mock_openstack import InvalidStateTransitionError, VMNotFoundError
from app.services.vm_service import VMService

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
Session = sessionmaker(bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def svc():
    return VMService(Session())


class TestVMServiceCreate:
    def test_create_returns_active_vm(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        assert vm["status"] == "ACTIVE"
        assert vm["name"] == "srv-1"

    def test_create_assigns_uuid(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        assert len(vm["id"]) == 36


class TestVMServiceLifecycle:
    def test_stop_and_start(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        stopped = svc.stop_vm(vm["id"])
        assert stopped["status"] == "STOPPED"

        started = svc.start_vm(vm["id"])
        assert started["status"] == "ACTIVE"

    def test_reboot(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        rebooted = svc.reboot_vm(vm["id"])
        assert rebooted["status"] == "ACTIVE"

    def test_delete(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        deleted = svc.delete_vm(vm["id"])
        assert deleted["status"] == "DELETED"


class TestVMServiceErrors:
    def test_get_nonexistent_raises(self, svc):
        with pytest.raises(VMNotFoundError):
            svc.get_vm("no-such-id")

    def test_start_active_raises(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        with pytest.raises(InvalidStateTransitionError):
            svc.start_vm(vm["id"])

    def test_stop_stopped_raises(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        svc.stop_vm(vm["id"])
        with pytest.raises(InvalidStateTransitionError):
            svc.stop_vm(vm["id"])

    def test_delete_deleted_raises(self, svc):
        vm = svc.create_vm("srv-1", "m1.small", "ubuntu-22.04")
        svc.delete_vm(vm["id"])
        with pytest.raises(VMNotFoundError):
            svc.delete_vm(vm["id"])


class TestVMServiceList:
    def test_list_empty(self, svc):
        assert svc.list_vms() == []

    def test_list_with_filter(self, svc):
        svc.create_vm("a", "m1.small", "ubuntu-22.04")
        vm2 = svc.create_vm("b", "m1.small", "ubuntu-22.04")
        svc.stop_vm(vm2["id"])

        assert len(svc.list_vms()) == 2
        assert len(svc.list_vms("ACTIVE")) == 1
        assert len(svc.list_vms("STOPPED")) == 1
