from abc import ABC, abstractmethod


class ComputeDriver(ABC):
    """Abstract interface for compute backends (OpenStack Nova, etc.)."""

    @abstractmethod
    def create_server(self, name: str, flavor: str, image: str) -> dict: ...

    @abstractmethod
    def start_server(self, server_id: str) -> dict: ...

    @abstractmethod
    def stop_server(self, server_id: str) -> dict: ...

    @abstractmethod
    def reboot_server(self, server_id: str) -> dict: ...

    @abstractmethod
    def delete_server(self, server_id: str) -> dict: ...

    @abstractmethod
    def get_server(self, server_id: str) -> dict | None: ...

    @abstractmethod
    def list_servers(self, status: str | None = None) -> list[dict]: ...
