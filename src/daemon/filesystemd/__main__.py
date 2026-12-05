# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
import socketserver
import threading
from pathlib import Path
from typing import NoReturn

from shared.utils import (
    install_shutdown_handler,
    logging_config,
    notify,
    shutdown,
)

from .main_handler import RequestHandler
from .rootfs_mgmt import rootfs_clean_all, rootfs_unmount_all

### set local constants

logger = logging.getLogger("filesystemd(main)")

### shutdown logic


def attempt_shutdown(socket_path: Path, exit_code: int = 0) -> NoReturn:
    logger.info("=== Shutting down... ===")
    notify("--status", "Stopping...")

    try:
        socket_path.unlink(missing_ok=True)
    except Exception:
        logger.exception("Unable to unlink socket.")

    try:
        rootfs_unmount_all()
    except Exception:
        logger.exception("Unable to unmount rootfs directories.")

    try:
        rootfs_clean_all()
    except Exception:
        logger.exception("Unable to clean rootfs directories.")

    logger.info("=== Shut down. ===")
    notify("--status", "Stopped.")

    raise SystemExit(exit_code)


### main daemon logic


def main() -> None:
    logging_config()

    if os.geteuid() != 0:
        logger.critical("Please run this as an administrator.")
        raise SystemExit(77)

    runtime_dir = os.environ.get("RUNTIME_DIRECTORY")
    if not runtime_dir:
        logger.critical("This cannot be run outside of systemd.")
        raise SystemExit(78)

    socket_path = Path(runtime_dir) / "fsrequests.sock"

    notify("--status", "Starting...")
    logger.info("=== Starting up... ===")

    try:
        rootfs_clean_all()
    except Exception:
        logger.exception("Unable to clean rootfs directories.")

    try:
        socket_path.unlink(missing_ok=True)
        server = socketserver.UnixStreamServer(str(socket_path), RequestHandler)
        os.chmod(socket_path, 0o666)
    except Exception:
        logger.exception("Socket creation failed unexpectedly.")
        attempt_shutdown(socket_path, 1)

    try:
        install_shutdown_handler(
            shutdown, lambda: threading.Thread(target=server.shutdown).start()
        )
    except Exception:
        logger.exception("SIGTERM handler installation failed unexpectedly.")
        attempt_shutdown(socket_path, 1)

    logger.info("=== Started up. ===")
    notify("--ready", "--status", "Monitoring for requests.")

    try:
        exit_code = 0
        with server:
            server.serve_forever()
    except Exception:
        exit_code = 1
        logger.exception("Request handler crashed unexpectedly.")

    attempt_shutdown(socket_path, exit_code)


if __name__ == "__main__":
    main()
