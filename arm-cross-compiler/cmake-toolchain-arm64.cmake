# CMake toolchain file for ARM 64-bit (aarch64) cross-compilation
# Usage: cmake -DCMAKE_TOOLCHAIN_FILE=cmake-toolchain-arm64.cmake ..

set(CMAKE_SYSTEM_NAME Linux)
set(CMAKE_SYSTEM_PROCESSOR aarch64)

set(CROSS_PREFIX aarch64-linux-gnu)

find_program(CMAKE_C_COMPILER   ${CROSS_PREFIX}-gcc   REQUIRED)
find_program(CMAKE_CXX_COMPILER ${CROSS_PREFIX}-g++   REQUIRED)
find_program(CMAKE_AR           ${CROSS_PREFIX}-ar     REQUIRED)
find_program(CMAKE_RANLIB       ${CROSS_PREFIX}-ranlib REQUIRED)
find_program(CMAKE_STRIP        ${CROSS_PREFIX}-strip  REQUIRED)

set(CMAKE_FIND_ROOT_PATH /usr/${CROSS_PREFIX})
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
