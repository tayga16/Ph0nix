# DB2010 engine source

The `qemu` submodule pins the public QEMU `v11.1.2` commit
`4fc49f46dc95d4a27de2509e7fceb2931e91faeb`. All DB2010 board code and subsequent
emulation changes are included in `patches/`, in the order recorded in
`source-lock.json`. Patch 0000 contains the original DB2010 port, including its
decoder sources and licenses. Later patches extend that port.

The previous local fork revision is recorded as `original_fork_commit` for
provenance. Publication changes the source packaging; the resulting emulation
source bytes are identical. Every patch and its output files have SHA-256
identities. Build scripts apply and verify the series and preserve unrelated
local modifications.

Initialize the submodules with `git submodule update --init --recursive`.
`frontends/build_desktop.py` and the Android native build scripts apply the
authenticated patches automatically. The Python research runner can initialize
and check them with `python -m db2010.development.source init`.

## K800i DB2020 trace profile

`db2020-k800i` is a separate QEMU machine. It uses an ARM926 and 16 MiB of RAM
at address zero as starting assumptions, not a verified K800i memory map.
Use `-m` and `-machine db2020-k800i,ram-base=ADDRESS` to adjust the probe RAM.
Load a local, little-endian ARM probe at an address within that RAM:

```sh
qemu/build/qemu-system-arm -machine db2020-k800i -nodefaults -display none \
  -device loader,file=probe.bin,addr=0,cpu-num=0,force-raw=on \
  -d unimp,guest_errors -D k800i.log
```

Unmapped accesses are logged and return a bus decode error. There is no Boot
ROM, firmware container loader, display, flash or M2 controller yet. The
Android roadmap lists the profile but does not offer firmware import for it.
The Android APK workflow exercises the trace with a synthetic probe. The
`test/k750i-android-apk` branch skips the K750i storage tests in this workflow.
