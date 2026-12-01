# SPDX-License-Identifier: GPL-3.0-only

import logging
import os
from pathlib import Path

from shared.utils import check_shutdown_state, run, shutdown

from .ctr_cmd import container_cmd
from .ctr_utils import filesystemd_call, get_filesystemd_state, user_hash

logger = logging.getLogger("containerd(main_mgmt)")


def container_start() -> None:
    while get_filesystemd_state() == "activating":
        shutdown.wait(1)

    if get_filesystemd_state() != "active":
        raise RuntimeError("fs daemon failed to start")

    os.makedirs(Path.home() / ".config/cshell", exist_ok=True)

    logger.info("Starting container shell...")

    check_shutdown_state()

    logger.info("(1/2) Mounting rootfs.")

    reply = filesystemd_call("mount")
    if reply != "mounted":
        raise RuntimeError(f"received response {reply!r} from fs daemon")

    check_shutdown_state()

    logger.info("(2/2) Starting container.")

    container_cmd(user_hash)
    check_shutdown_state()

    logger.info("Started container shell.")


def container_stop() -> None:
    logger.info("Stopping container shell...")

    logger.info("(1/2) Stopping container.")

    try:
        run(["podman", "container", "stop", "-it", "30", f"cshell-{user_hash}"])
        run(["podman", "container", "rm", "-if", f"cshell-{user_hash}"])
    finally:
        logger.info("(2/2) Unmounting rootfs.")

        reply = filesystemd_call("unmount")
        if reply != "unmounted":
            raise RuntimeError(f"received response {reply!r} from fs daemon")

    logger.info("Stopped container shell.")
