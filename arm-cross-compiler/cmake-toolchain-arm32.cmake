# CMake toolchain file for ARM 32-bit (armhf) cross-compilation
# Usage: cmake -DCMAKE_TOOLCHAIN_FILE=cmake-toolchain-arm32.cmake ..

set(CMAKE_SYSTEM_NAME Linux)
set(CMAKE_SYSTEM_PROCESSOR arm)

set(CROSS_PREFIX arm-linux-gnueabihf)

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
