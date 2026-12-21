Package lists for live-build. `*.list.chroot` is installed into the live
system and copied to disk by the installer.

Recommends are turned off (`--apt-recommends false` in auto/config) to keep
the ISO under GitHub's 2 GiB file limit, so anything the desktop needs must be
listed explicitly. The Build ISO workflow checks every name against Debian
trixie before it starts the (long) live-build run.
