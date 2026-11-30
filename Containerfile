FROM scratch AS final

# copy over daemons
COPY src/daemon/containerd /system_files/usr/lib/subsystem/daemon/
COPY src/daemon/filesystemd /system_files/usr/lib/subsystem/daemon/
COPY src/daemon/shared /system_files/usr/lib/subsystem/daemon/

# copy over utilities