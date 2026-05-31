# ARM Cross-Compiler on Intel Ultra Core / Ubuntu 24.04

在 Intel Ultra Core (x86_64) 的 Ubuntu 24.04 上，建置可編譯 ARM 執行檔的 cross compiler 環境。

## 支援目標架構

| 目標架構 | 工具鏈前綴 | 說明 |
|---|---|---|
| ARM 32-bit (armhf) | `arm-linux-gnueabihf-` | Raspberry Pi 2/3 32-bit、嵌入式 ARM Cortex-A |
| ARM 64-bit (aarch64) | `aarch64-linux-gnu-` | Raspberry Pi 3/4/5 64-bit、NVIDIA Jetson、Apple M 系列 |

---

## 快速安裝

```bash
chmod +x setup.sh
sudo ./setup.sh
```

腳本會自動完成：
1. 安裝 apt 工具鏈套件
2. 安裝 QEMU user-mode emulator（可在 x86 機器上直接執行 ARM 執行檔）
3. 設定 binfmt 讓系統自動選擇正確的模擬器
4. 執行 smoke test 驗證環境

---

## 手動安裝步驟

### 1. 安裝工具鏈

```bash
sudo apt-get update

# ARM 32-bit
sudo apt-get install -y \
    gcc-arm-linux-gnueabihf \
    g++-arm-linux-gnueabihf \
    binutils-arm-linux-gnueabihf \
    libc6-dev-armhf-cross

# ARM 64-bit
sudo apt-get install -y \
    gcc-aarch64-linux-gnu \
    g++-aarch64-linux-gnu \
    binutils-aarch64-linux-gnu \
    libc6-dev-arm64-cross
```

### 2. 安裝 QEMU（用於在 x86 上執行 ARM 程式）

```bash
sudo apt-get install -y \
    qemu-user \
    qemu-user-static \
    binfmt-support

sudo update-binfmts --enable qemu-arm
sudo update-binfmts --enable qemu-aarch64
```

---

## 使用方式

### 直接使用 gcc / g++

```bash
# 編譯 ARM 32-bit C 程式
arm-linux-gnueabihf-gcc -o hello_arm32 hello.c

# 編譯 ARM 64-bit C 程式
aarch64-linux-gnu-gcc -o hello_arm64 hello.c

# 編譯 ARM 32-bit C++ 程式
arm-linux-gnueabihf-g++ -std=c++17 -o hello_cpp_arm32 hello.cpp

# 編譯 ARM 64-bit C++ 程式
aarch64-linux-gnu-g++ -std=c++17 -o hello_cpp_arm64 hello.cpp
```

### 確認編譯結果

```bash
file hello_arm32
# hello_arm32: ELF 32-bit LSB executable, ARM, EABI5 version 1 ...

file hello_arm64
# hello_arm64: ELF 64-bit LSB executable, ARM aarch64, version 1 ...
```

### 在 x86 主機上直接執行 ARM 執行檔（QEMU）

```bash
qemu-arm-static    ./hello_arm32
qemu-aarch64-static ./hello_arm64
```

設定好 binfmt 後可省略 qemu-*-static，直接執行：

```bash
./hello_arm32
./hello_arm64
```

---

## 使用 Makefile

```bash
cd test/
make all       # 編譯全部目標
make run32     # 執行 ARM 32-bit 測試
make run64     # 執行 ARM 64-bit 測試
make clean     # 清除編譯結果
```

---

## 使用 CMake

### ARM 32-bit

```bash
mkdir build_arm32 && cd build_arm32
cmake -DCMAKE_TOOLCHAIN_FILE=../cmake-toolchain-arm32.cmake ..
make
```

### ARM 64-bit

```bash
mkdir build_arm64 && cd build_arm64
cmake -DCMAKE_TOOLCHAIN_FILE=../cmake-toolchain-arm64.cmake ..
make
```

---

## 常見編譯旗標

| 旗標 | 說明 |
|---|---|
| `-march=armv7-a` | 指定 ARM 架構（32-bit） |
| `-mfpu=neon` | 啟用 NEON SIMD 指令 |
| `-mfloat-abi=hard` | 使用硬體浮點 ABI |
| `-march=armv8-a` | 指定 ARMv8 架構（64-bit） |
| `-O2` | 最佳化等級 2 |
| `--sysroot=/path/to/sysroot` | 指定目標 sysroot（交叉連結函式庫） |

---

## 版本確認

```bash
arm-linux-gnueabihf-gcc --version
aarch64-linux-gnu-gcc --version
```

---

## 目錄結構

```
arm-cross-compiler/
├── setup.sh                      # 自動安裝腳本
├── cmake-toolchain-arm32.cmake   # CMake 32-bit toolchain 設定
├── cmake-toolchain-arm64.cmake   # CMake 64-bit toolchain 設定
├── README.md
└── test/
    ├── hello.c                   # C 測試程式
    ├── hello.cpp                 # C++ 測試程式
    └── Makefile                  # 測試用 Makefile
```

---

## 環境資訊

- **Host**: Intel Ultra Core, x86_64
- **Host OS**: Ubuntu 24.04 LTS
- **Toolchain**: gcc-arm-linux-gnueabihf / gcc-aarch64-linux-gnu (Ubuntu apt)
- **Emulator**: QEMU user-mode static
