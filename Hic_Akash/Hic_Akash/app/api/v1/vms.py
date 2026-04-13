from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.drivers.mock_openstack import InvalidStateTransitionError, VMNotFoundError
from app.schemas.vm import VMActionResponse, VMCreate, VMListResponse, VMResponse
from app.services.vm_service import VMService

router = APIRouter(prefix="/vms", tags=["Virtual Machines"])


def _get_service(db: Session = Depends(get_db)) -> VMService:
    return VMService(db)


@router.post(
    "",
    response_model=VMResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new VM",
)
def create_vm(
    payload: VMCreate,
    svc: VMService = Depends(_get_service),
):
    vm = svc.create_vm(payload.name, payload.flavor, payload.image)
    return vm


@router.get("", response_model=VMListResponse, summary="List all VMs")
def list_vms(
    status_filter: str | None = Query(
        None, alias="status", description="Filter by VM status (e.g. ACTIVE, STOPPED)"
    ),
    svc: VMService = Depends(_get_service),
):
    vms = svc.list_vms(status_filter)
    return VMListResponse(vms=vms, count=len(vms))


@router.get("/{vm_id}", response_model=VMResponse, summary="Get VM details")
def get_vm(vm_id: str, svc: VMService = Depends(_get_service)):
    try:
        return svc.get_vm(vm_id)
    except VMNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VM {vm_id} not found",
        )


@router.post(
    "/{vm_id}/start",
    response_model=VMActionResponse,
    summary="Start a stopped VM",
)
def start_vm(vm_id: str, svc: VMService = Depends(_get_service)):
    return _perform_action(svc.start_vm, vm_id, "start")


@router.post(
    "/{vm_id}/stop",
    response_model=VMActionResponse,
    summary="Stop a running VM",
)
def stop_vm(vm_id: str, svc: VMService = Depends(_get_service)):
    return _perform_action(svc.stop_vm, vm_id, "stop")


@router.post(
    "/{vm_id}/reboot",
    response_model=VMActionResponse,
    summary="Reboot a VM",
)
def reboot_vm(vm_id: str, svc: VMService = Depends(_get_service)):
    return _perform_action(svc.reboot_vm, vm_id, "reboot")


@router.delete(
    "/{vm_id}",
    response_model=VMActionResponse,
    summary="Delete (terminate) a VM",
)
def delete_vm(vm_id: str, svc: VMService = Depends(_get_service)):
    return _perform_action(svc.delete_vm, vm_id, "delete")


def _perform_action(action_fn, vm_id: str, action_name: str) -> VMActionResponse:
    try:
        result = action_fn(vm_id)
        return VMActionResponse(
            id=result["id"],
            status=result["status"],
            message=f"VM {action_name} successful",
        )
    except VMNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VM {vm_id} not found",
        )
    except InvalidStateTransitionError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )
