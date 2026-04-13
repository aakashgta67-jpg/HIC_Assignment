"""API integration tests for VM lifecycle endpoints."""


class TestCreateVM:
    def test_create_vm_success(self, client):
        resp = client.post(
            "/api/v1/vms",
            json={"name": "web-01", "flavor": "m1.small", "image": "ubuntu-22.04"},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "web-01"
        assert data["flavor"] == "m1.small"
        assert data["image"] == "ubuntu-22.04"
        assert data["status"] == "ACTIVE"
        assert "id" in data

    def test_create_vm_missing_field(self, client):
        resp = client.post("/api/v1/vms", json={"name": "web-01"})
        assert resp.status_code == 422

    def test_create_vm_empty_name(self, client):
        resp = client.post(
            "/api/v1/vms",
            json={"name": "", "flavor": "m1.small", "image": "ubuntu-22.04"},
        )
        assert resp.status_code == 422


class TestListVMs:
    def test_list_empty(self, client):
        resp = client.get("/api/v1/vms")
        assert resp.status_code == 200
        data = resp.json()
        assert data["count"] == 0
        assert data["vms"] == []

    def test_list_after_create(self, client, created_vm):
        resp = client.get("/api/v1/vms")
        data = resp.json()
        assert data["count"] == 1
        assert data["vms"][0]["id"] == created_vm["id"]

    def test_list_filter_by_status(self, client, created_vm):
        resp = client.get("/api/v1/vms?status=ACTIVE")
        assert resp.json()["count"] == 1

        resp = client.get("/api/v1/vms?status=STOPPED")
        assert resp.json()["count"] == 0


class TestGetVM:
    def test_get_existing(self, client, created_vm):
        resp = client.get(f"/api/v1/vms/{created_vm['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == created_vm["id"]

    def test_get_nonexistent(self, client):
        resp = client.get("/api/v1/vms/nonexistent-id")
        assert resp.status_code == 404


class TestStopVM:
    def test_stop_active_vm(self, client, created_vm):
        resp = client.post(f"/api/v1/vms/{created_vm['id']}/stop")
        assert resp.status_code == 200
        assert resp.json()["status"] == "STOPPED"

    def test_stop_already_stopped(self, client, created_vm):
        client.post(f"/api/v1/vms/{created_vm['id']}/stop")
        resp = client.post(f"/api/v1/vms/{created_vm['id']}/stop")
        assert resp.status_code == 409


class TestStartVM:
    def test_start_stopped_vm(self, client, created_vm):
        client.post(f"/api/v1/vms/{created_vm['id']}/stop")
        resp = client.post(f"/api/v1/vms/{created_vm['id']}/start")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ACTIVE"

    def test_start_already_active(self, client, created_vm):
        resp = client.post(f"/api/v1/vms/{created_vm['id']}/start")
        assert resp.status_code == 409


class TestRebootVM:
    def test_reboot_active_vm(self, client, created_vm):
        resp = client.post(f"/api/v1/vms/{created_vm['id']}/reboot")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ACTIVE"

    def test_reboot_stopped_vm(self, client, created_vm):
        client.post(f"/api/v1/vms/{created_vm['id']}/stop")
        resp = client.post(f"/api/v1/vms/{created_vm['id']}/reboot")
        assert resp.status_code == 409


class TestDeleteVM:
    def test_delete_active_vm(self, client, created_vm):
        resp = client.delete(f"/api/v1/vms/{created_vm['id']}")
        assert resp.status_code == 200
        assert resp.json()["status"] == "DELETED"

        resp = client.get(f"/api/v1/vms/{created_vm['id']}")
        assert resp.status_code == 404

    def test_delete_stopped_vm(self, client, created_vm):
        client.post(f"/api/v1/vms/{created_vm['id']}/stop")
        resp = client.delete(f"/api/v1/vms/{created_vm['id']}")
        assert resp.status_code == 200

    def test_delete_nonexistent(self, client):
        resp = client.delete("/api/v1/vms/nonexistent-id")
        assert resp.status_code == 404
