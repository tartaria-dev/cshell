# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
import sys

from shared.classes import ShutdownRequested
from shared.utils import (
    install_shutdown_handler,
    logging_config,
    notify,
    shutdown,
)

from .main_mgmt import container_start, container_stop
from .main_monitor import container_supervisor

### local constants

logger = logging.getLogger("containerd(main)")

### main daemon logic


def attempt_shutdown(exit_code: int = 0) -> None:
    notify("--status", "Stopping...")
    logger.info("=== Shutting down... ===")

    try:
        container_stop()
    except Exception:
        logger.exception("Shutdown failed, manual intervention is required.")
        exit_code = 1

    logger.info("=== Shut down. ===")
    notify("--status", "Stopped.")

    sys.exit(exit_code)


def main() -> None:
    logging_config()

    if os.geteuid() == 0:
        logger.critical("Please do not run this as an administrator.")
        raise SystemExit(77)

    if not os.environ.get("INVOCATION_ID"):
        logger.critical("This cannot be run outside of systemd.")
        raise SystemExit(78)

    install_shutdown_handler(shutdown)

    notify("--status", "Starting...")
    logger.info("=== Starting up... ===")

    try:
        container_start()
    except ShutdownRequested:
        logger.info("Received SIGTERM, shutting down.")
        attempt_shutdown()
    except Exception:
        logger.exception("Startup failed, exiting.")
        attempt_shutdown(1)

    logger.info("=== Started up. ===")
    notify("--ready", "--status", "CShell is running.")

    try:
        container_supervisor()
    except ShutdownRequested:
        logger.info("Received SIGTERM, shutting down.")
    except Exception:
        logger.exception("CShell failed unexpectedly, shutting down.")
        attempt_shutdown(1)

    attempt_shutdown()


if __name__ == "__main__":
    main()
