FROM scratch AS final

# copy over cshell stuffs
COPY src /system_files/usr/lib/cshell

# copy over services
COPY systemd /system_files/usr/lib/systemd

# copy over shell handoff
COPY scripts/cshell.sh /system_files/etc/profile.d/