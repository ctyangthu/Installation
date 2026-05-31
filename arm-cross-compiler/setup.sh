#!/usr/bin/env bash
# ARM Cross-Compiler Setup Script
# Target: Intel Ultra Core / Ubuntu 24.04 (x86_64) -> ARM (32-bit armhf & 64-bit aarch64)

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()    { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC} $*"; }
error()   { echo -e "${RED}[ERROR]${NC} $*"; exit 1; }

# ------------------------------------------------------------
# Check prerequisites
# ------------------------------------------------------------
check_os() {
    if [[ "$(uname -m)" != "x86_64" ]]; then
        error "This script targets x86_64 hosts only (Intel/AMD 64-bit)."
    fi

    if ! grep -q "Ubuntu" /etc/os-release 2>/dev/null; then
        warn "Non-Ubuntu system detected. Proceeding, but results may vary."
    fi

    local ver
    ver=$(grep VERSION_ID /etc/os-release | cut -d= -f2 | tr -d '"')
    info "Host OS: Ubuntu ${ver} (x86_64)"
}

# ------------------------------------------------------------
# Install toolchain packages
# ------------------------------------------------------------
install_toolchains() {
    info "Updating package lists..."
    sudo apt-get update -q

    info "Installing ARM 32-bit (armhf) cross-compiler..."
    sudo apt-get install -y \
        gcc-arm-linux-gnueabihf \
        g++-arm-linux-gnueabihf \
        binutils-arm-linux-gnueabihf \
        libc6-dev-armhf-cross

    info "Installing ARM 64-bit (aarch64) cross-compiler..."
    sudo apt-get install -y \
        gcc-aarch64-linux-gnu \
        g++-aarch64-linux-gnu \
        binutils-aarch64-linux-gnu \
        libc6-dev-arm64-cross

    info "Installing supporting tools..."
    sudo apt-get install -y \
        make \
        cmake \
        ninja-build \
        qemu-user \
        qemu-user-static \
        file \
        binfmt-support
}

# ------------------------------------------------------------
# Register QEMU binfmt handlers (run ARM binaries transparently)
# ------------------------------------------------------------
setup_binfmt() {
    info "Registering QEMU binfmt handlers..."
    sudo update-binfmts --enable qemu-arm   2>/dev/null || true
    sudo update-binfmts --enable qemu-aarch64 2>/dev/null || true

    if systemctl is-active --quiet binfmt-support 2>/dev/null; then
        sudo systemctl restart binfmt-support
    fi
}

# ------------------------------------------------------------
# Verify installations
# ------------------------------------------------------------
verify() {
    local ok=true

    check_tool() {
        if command -v "$1" &>/dev/null; then
            info "  $1  -> $($1 --version 2>&1 | head -1)"
        else
            warn "  $1 not found"
            ok=false
        fi
    }

    info "Verifying ARM 32-bit toolchain:"
    check_tool arm-linux-gnueabihf-gcc
    check_tool arm-linux-gnueabihf-g++
    check_tool arm-linux-gnueabihf-ld

    info "Verifying ARM 64-bit toolchain:"
    check_tool aarch64-linux-gnu-gcc
    check_tool aarch64-linux-gnu-g++
    check_tool aarch64-linux-gnu-ld

    info "Verifying QEMU user-mode emulators:"
    check_tool qemu-arm-static
    check_tool qemu-aarch64-static

    $ok && info "All tools verified successfully." || warn "Some tools are missing."
}

# ------------------------------------------------------------
# Compile and run hello-world smoke tests
# ------------------------------------------------------------
smoke_test() {
    local tmpdir
    tmpdir=$(mktemp -d)
    trap 'rm -rf "$tmpdir"' RETURN

    cat > "${tmpdir}/hello.c" <<'EOF'
#include <stdio.h>
int main(void) {
    printf("Hello from ARM!\n");
    return 0;
}
EOF

    info "Smoke test: ARM 32-bit (armhf)..."
    arm-linux-gnueabihf-gcc -o "${tmpdir}/hello_arm32" "${tmpdir}/hello.c"
    local arch32
    arch32=$(file "${tmpdir}/hello_arm32" | grep -o "ARM.*" || echo "unknown")
    info "  Binary: ${arch32}"
    local out32
    out32=$(qemu-arm-static "${tmpdir}/hello_arm32" 2>&1)
    info "  Run:    ${out32}"

    info "Smoke test: ARM 64-bit (aarch64)..."
    aarch64-linux-gnu-gcc -o "${tmpdir}/hello_arm64" "${tmpdir}/hello.c"
    local arch64
    arch64=$(file "${tmpdir}/hello_arm64" | grep -o "ARM.*" || echo "unknown")
    info "  Binary: ${arch64}"
    local out64
    out64=$(qemu-aarch64-static "${tmpdir}/hello_arm64" 2>&1)
    info "  Run:    ${out64}"

    info "Smoke tests passed."
}

# ------------------------------------------------------------
# Main
# ------------------------------------------------------------
main() {
    info "=== ARM Cross-Compiler Setup for Ubuntu 24.04 ==="
    check_os
    install_toolchains
    setup_binfmt
    verify
    smoke_test
    info "=== Setup complete! ==="
    echo
    echo "Quick reference:"
    echo "  ARM 32-bit compile:  arm-linux-gnueabihf-gcc  -o out file.c"
    echo "  ARM 64-bit compile:  aarch64-linux-gnu-gcc    -o out file.c"
    echo "  Run (32-bit):        qemu-arm-static    ./out"
    echo "  Run (64-bit):        qemu-aarch64-static ./out"
}

main "$@"
