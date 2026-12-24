#!/bin/sh
# Builds the plugin, optimized (PROFILE= for a quick build of slow code). The host's functions are found in the program that loads it.
cd "$(dirname "$0")" && mkdir -p build
case $(uname) in Darwin) open="--link-flag -Wl,-undefined,dynamic_lookup" ;; *) open="" ;; esac
exec coil build src/plugin.coil --shared ${PROFILE---release} $open -o build/stogir-python.dylib
