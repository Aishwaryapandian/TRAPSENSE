
from typing import Dict, List, Optional

from app.core.config import settings
from app.core.logging import logger
from app.services.decoys.http_decoy import HTTPDecoyServer


class DecoyManager:
    """Registry and lifecycle manager for TRAPSENSE decoy instances."""

    def __init__(self):
        self._decoys: Dict[str, HTTPDecoyServer] = {}

    def get_or_create_primary_decoy(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        decoy_id: Optional[str] = None,
    ) -> HTTPDecoyServer:
        """Retrieve or initialize the primary HTTP decoy instance."""
        target_id = decoy_id or settings.DECOY_DEFAULT_NAME

        if target_id not in self._decoys:
            target_host = host or settings.DECOY_DEFAULT_HOST
            target_port = port or settings.DECOY_DEFAULT_PORT

            self._decoys[target_id] = HTTPDecoyServer(
                host=target_host,
                port=target_port,
                decoy_id=target_id,
            )

        return self._decoys[target_id]

    def get_decoy(self, decoy_id: str) -> Optional[HTTPDecoyServer]:
        """Retrieve a specific decoy instance by ID."""
        return self._decoys.get(decoy_id)

    def list_decoys(self) -> List[HTTPDecoyServer]:
        """List all registered decoy instances."""
        return list(self._decoys.values())

    async def start_decoy(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        decoy_id: Optional[str] = None,
    ) -> HTTPDecoyServer:
        """Start or create and start a decoy."""

        target_id = decoy_id or settings.DECOY_DEFAULT_NAME

        decoy = self.get_or_create_primary_decoy(
            host=host,
            port=port,
            decoy_id=target_id,
        )

        if not decoy.is_running:
            if host:
                # Reuse HTTPDecoyServer's host validation.
                validated_decoy = HTTPDecoyServer(
                    host=host,
                    port=port or decoy.port,
                    decoy_id=target_id,
                )
                decoy.host = validated_decoy.host

            if port:
                decoy.port = port

        await decoy.start()
        return decoy

    async def stop_decoy(self, decoy_id: Optional[str] = None) -> bool:
        """Stop a specific decoy or the primary decoy."""
        target_id = decoy_id or settings.DECOY_DEFAULT_NAME
        decoy = self._decoys.get(target_id)

        if decoy:
            return await decoy.stop()

        return True

    async def stop_all(self) -> None:
        """Stop all running decoy instances."""
        for decoy in self._decoys.values():
            if decoy.is_running:
                try:
                    await decoy.stop()
                except Exception as exc:
                    logger.error(
                        "Error stopping decoy '%s': %s",
                        decoy.decoy_id,
                        exc,
                    )


decoy_manager = DecoyManager()
