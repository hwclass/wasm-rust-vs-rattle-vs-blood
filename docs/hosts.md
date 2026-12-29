# Host setup

The full suite uses Bash, Python 3.9 or later, a C11 compiler available as cc, curl, tar with xz and gzip support, and Node 22 or later. Python uses only the standard library. No npm or pip installation is required.

| Platform | Native host setup |
|---|---|
| Linux x86-64 with glibc | Tested here on Debian 13 |
| Linux arm64 with glibc | Pinned archives provided, untested here |
| macOS on Apple Silicon | Pinned archives provided, untested here. Use native arm64 Terminal and Xcode Command Line Tools. |
| Windows | Use x86-64 Linux via WSL2 for the full suite. The offline demo opens directly in a browser. |
| Intel Mac or another platform | Run the Node path with Bash and Python or open the browser demo. |

## Debian and Ubuntu

Install missing host tools with your package manager. For example, on Debian with Node 22+ already installed, run the following.

```sh
sudo apt-get install build-essential python3 curl ca-certificates xz-utils
./setup.sh
./test.sh
./benchmark.sh --quick
```

## Native libraries

[setup.sh](../setup.sh) selects release archives for the host and verifies pinned SHA-256 digests before extraction. On Linux x86-64 these archives total about 347 MB. Allow 3 GB of free disk space. SDK files under `.engines/` stay local. Re-run setup after moving the repository because the native executables link to their local library paths.

- [Wasmtime 52.0.1](https://github.com/bytecodealliance/wasmtime/releases/tag/v52.0.1) supplies the [C API](https://docs.wasmtime.dev/c-api/) archive.
- [Wasmer 7.6.0](https://github.com/wasmerio/wasmer/releases/tag/v7.6.0) supplies its C library in the release bundle.
- [Node](https://nodejs.org/) comes from your PATH. The reference host used Node 24.24.0. Your exact Node and V8 versions appear in the results.

The shell scripts never install a global runtime. They compile two small C executables from one source. The binaries link directly to libwasmtime and libwasmer. A separate CLI installation is unnecessary.

## Troubleshooting

- If a command is missing, check `python3 --version`, `cc --version` and `node --version`. For a native-only run use `./setup.sh wasmtime` or `./setup.sh wasmer` followed by the matching runtime flag.
- For a hash mismatch after a failed transfer, inspect the named file in `.engines/cache/` against the official release digest and remove an incomplete download before retrying. Never bypass the checksum.
- If you receive a permission error after extracting a ZIP, run `chmod +x *.sh tools/*.sh` from the repository root.
- Keep the terminal open and allow the full run to finish. Only completed runs have a summary. Regenerate it with `./report.sh` followed by the run directory.
- Source builds are optional and have [additional requirements](rebuild.md). The bundled Wasm files work without any language compiler.
