#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rt=${1:-all}
case "$rt" in all|node|wasmtime|wasmer) ;; *) echo 'Usage: ./setup.sh [all|node|wasmtime|wasmer]' >&2; exit 2;; esac
python3 -c 'import sys; assert sys.version_info >= (3,9), "Python 3.9+ required"'
if [[ $rt == all || $rt == node ]]; then
  node -e 'if(+process.versions.node.split(".")[0]<22)throw Error("Use Node 22+"); console.log("Node",process.version)'
  [[ $rt != node ]] || exit 0
fi
for tool in curl tar cc; do command -v "$tool" >/dev/null || { echo "Missing $tool"; exit 2; }; done
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)
    wt=x86_64-linux; wm=linux-amd64
    sha_t=a700878350b2bd6ac51396504acb7c5ef89817dd8e72f9e8a7be5888396c65e2
    sha_m=82f7efcd2af16a79498d2edde4ea1b6588440c88e7ec82560feea92f6fd5c417 ;;
  Linux-aarch64)
    wt=aarch64-linux; wm=linux-aarch64
    sha_t=5d4362d027f65428c39c2b79fd1f59c757770efdff33dacd6e419c56efad6bc3
    sha_m=e9371a45b30661c78810119b2a130f76762b52562f5a50881d1096e6eb3f0f10 ;;
  Darwin-arm64)
    wt=aarch64-macos; wm=darwin-arm64
    sha_t=225fea0c00601820a3e6a61a6cc1ad7556c48c4aaab18058901470aaf2524fbf
    sha_m=d3f071b3c09cf0ba847d0a734ee8da50fe37d4c97d2cea36a7230cf93cbe227a ;;
  *) echo 'No pinned native SDKs here. Use ./setup.sh node or the browser demo.' >&2; exit 2 ;;
esac
base="$PWD/.engines"
mkdir -p "$base/bin" "$base/cache"
install_engine(){
  local name=$1 url=$2 digest=$3 version=$4 strip=$5
  local pkg="$base/cache/${url##*/}" dest="$base/$name-$version"
  if [[ ! -f "$pkg" ]]; then
    curl -fLsS --retry 3 "$url" -o "$pkg.part"
    mv "$pkg.part" "$pkg"
  fi
  python3 - "$pkg" "$digest" <<'PY'
import sys,hashlib
h=hashlib.sha256()
with open(sys.argv[1],'rb') as f:
    for block in iter(lambda:f.read(1048576),b''): h.update(block)
if h.hexdigest()!=sys.argv[2]: sys.exit('Archive hash mismatch: '+sys.argv[1])
PY
  if [[ ! -f "$dest/$digest.ok" ]]; then
    mkdir -p "$dest"
    tar -xf "$pkg" --strip-components="$strip" -C "$dest"
    touch "$dest/$digest.ok"
  fi
  cc -std=c11 -O3 -Wall -Wextra -I"$dest/include" runners/native.c \
    -L"$dest/lib" -Wl,-rpath,"$dest/lib" -l"$name" -o "$base/bin/$name"
  "$base/bin/$name" modules/rattle-checked.wasm cold >/dev/null
  printf '%s\n' "$version" "$digest" >"$base/bin/$name.version"
  echo "$name $version ready"
}
if [[ $rt == all || $rt == wasmtime ]]; then
  install_engine wasmtime "https://github.com/bytecodealliance/wasmtime/releases/download/v52.0.1/wasmtime-v52.0.1-$wt-c-api.tar.xz" "$sha_t" 52.0.1 1
fi
if [[ $rt == all || $rt == wasmer ]]; then
  install_engine wasmer "https://github.com/wasmerio/wasmer/releases/download/v7.6.0/wasmer-$wm.tar.gz" "$sha_m" 7.6.0 0
fi
