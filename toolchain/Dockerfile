# Recovery recipe, NOT a built/archived container image.
# Pin the actual base image digest and record compiler/game versions before production.
FROM debian:13-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends wine64 xvfb xauth fonts-liberation python3 python3-venv python3-pip git git-lfs ca-certificates xz-utils && rm -rf /var/lib/apt/lists/*
WORKDIR /work
COPY tools/packages/wine/wine-mono-9.4.0-x86.msi /opt/install/wine-mono.msi
RUN WINEARCH=win64 WINEPREFIX=/opt/wineprefix xvfb-run -a /usr/lib/wine/wine64 msiexec /i Z:\\opt\\install\\wine-mono.msi /qn /norestart
ENV WINEPREFIX=/opt/wineprefix
# Mount this repository at /work. Compiler + legitimate game runtime must be mounted separately.
# Crowbar is a GUI frontend and is not a replacement for the matching game's studiomdl + DLLs.
CMD ["/bin/bash"]
