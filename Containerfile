FROM archlinux:latest AS base

# build staticfs dsks
RUN --mount=type=tmpfs,dst=/tmp \
    --mount=type=tmpfs,dst=/root \
    --mount=type=bind,src=scripts/build_staticfs.sh,dst=/build.sh \
    bash /build.sh

FROM scratch AS final

# copy over cshell stuffs
COPY src /system_files/usr/lib/cshell

# copy over staticfs dsks
COPY --from=base /*.dsk /system_files/usr/lib/cshell/staticfs/

# copy over services
COPY services /system_files/usr/lib/systemd

# copy over shell handoff
COPY scripts/cshell.sh /system_files/etc/profile.d/