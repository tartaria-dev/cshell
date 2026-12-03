# SPDX-License-Identifier: GPL-3.0-only

### imports

from pathlib import Path
from typing import Final

### shared constants (RO)

RW_LIB_DIR: Final = Path("/var/lib/cshell")
RO_LIB_DIR: Final = Path("/usr/lib/cshell")

### shared lists/tuples (RO)

child_dirs: Final = ("bin", "sbin", "lib", "lib64", "etc", "var", "srv", "opt", "usr")
parent_dirs: Final = tuple(
    f"{base}/{sub}" for base in ("rootfs", "overlay/base") for sub in child_dirs
) + ("rootfs", "overlay/base")
