#!/bin/sh
# Run from the extracted whisper.cpp v1.9.6 source on Apple Silicon with CMake.
set -eu
flags="-ffile-prefix-map=$PWD=."
cmake -B out -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=OFF -DGGML_METAL=OFF \
  -DWHISPER_BUILD_TESTS=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=14.0 \
  "-DCMAKE_C_FLAGS=$flags" "-DCMAKE_CXX_FLAGS=$flags"
cmake --build out -j 4 --target whisper-cli
