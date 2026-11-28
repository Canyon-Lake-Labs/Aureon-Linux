# syntax=docker/dockerfile:1
# Disposable ISO build environment. Never used at runtime.
FROM debian:trixie-slim

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8

RUN set -eux; \
    sed -i 's|deb.debian.org|mirror.rackspace.com|g' /etc/apt/sources.list.d/debian.sources 2>/dev/null || true; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        debootstrap \
        squashfs-tools \
        xorriso \
        grub-common \
        grub-pc-bin \
        grub-efi-amd64-bin \
        grub-efi-amd64-signed \
        shim-signed \
        mtools \
        dosfstools \
        isolinux \
        syslinux-common \
        syslinux-efi \
        e2fsprogs \
        gpg \
        gpgv \
        curl \
        wget \
        ca-certificates \
        python3 \
        python3-pil \
        fonts-dejavu-core \
        vorbis-tools \
        rsync \
        xz-utils \
        zstd \
        file \
        jq \
        libarchive-tools \
        kmod \
        uuid-runtime \
        dpkg-dev \
        debhelper \
        fakeroot \
        apt-utils \
        gnupg \
        less \
        nano \
        python3-pytest \
        python3-psutil \
        python3-apt \
        python3-pyside6.qtcore \
        python3-pyside6.qtgui \
        python3-pyside6.qtwidgets \
        python3-pyside6.qtnetwork \
        python3-pyside6.qtsvg \
        libegl1 \
        libgl1 \
        libxkbcommon0 \
        libdbus-1-3 \
        libfontconfig1; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /src
