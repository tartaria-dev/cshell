FROM scratch AS final

# copy over daemons
COPY src/daemon /system_files/usr/lib/cshell/daemon

# copy over utilities
COPY src/utils /system_files/usr/lib/cshell/utils

# copy over services
COPY systemd /system_files/usr/lib/systemd

# copy over shell handoff
COPY scripts/cshell.sh /system_files/etc/profile.d/