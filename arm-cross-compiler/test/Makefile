# Cross-compilation targets for ARM 32-bit (armhf) and ARM 64-bit (aarch64)

CC_ARM32  = arm-linux-gnueabihf-gcc
CXX_ARM32 = arm-linux-gnueabihf-g++
CC_ARM64  = aarch64-linux-gnu-gcc
CXX_ARM64 = aarch64-linux-gnu-g++

CFLAGS   = -Wall -O2
CXXFLAGS = -Wall -O2 -std=c++17

QEMU_ARM32  = qemu-arm-static
QEMU_ARM64  = qemu-aarch64-static

.PHONY: all clean run32 run64

all: hello_arm32 hello_arm64 hello_cpp_arm32 hello_cpp_arm64

hello_arm32: hello.c
	$(CC_ARM32) $(CFLAGS) -o $@ $<

hello_arm64: hello.c
	$(CC_ARM64) $(CFLAGS) -o $@ $<

hello_cpp_arm32: hello.cpp
	$(CXX_ARM32) $(CXXFLAGS) -o $@ $<

hello_cpp_arm64: hello.cpp
	$(CXX_ARM64) $(CXXFLAGS) -o $@ $<

run32: hello_arm32 hello_cpp_arm32
	@echo "--- C (ARM 32-bit) ---"
	$(QEMU_ARM32) ./hello_arm32
	@echo "--- C++ (ARM 32-bit) ---"
	$(QEMU_ARM32) ./hello_cpp_arm32

run64: hello_arm64 hello_cpp_arm64
	@echo "--- C (ARM 64-bit) ---"
	$(QEMU_ARM64) ./hello_arm64
	@echo "--- C++ (ARM 64-bit) ---"
	$(QEMU_ARM64) ./hello_cpp_arm64

clean:
	rm -f hello_arm32 hello_arm64 hello_cpp_arm32 hello_cpp_arm64
