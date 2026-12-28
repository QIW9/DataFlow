#!/usr/bin/env bash
# Fetch the files used by the CPU replay into the configured assets directory.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "${DF_ASSETS:?Source the setup activation file first}"
cd "$DF_ASSETS"
fetch_checked() {
    local url=$1 dest=$2 digest=$3
    if [ -f "$dest" ]; then
        printf '%s  %s\n' "$digest" "$dest" | sha256sum -c -
        return
    fi
    mkdir -p "$(dirname "$dest")"
    local tmp
    tmp=$(mktemp "$dest.XXXXXXXX")
    curl --fail --silent --show-error --location --retry 2 --max-time 900 "$url" -o "$tmp"
    printf '%s  %s\n' "$digest" "$tmp" | sha256sum -c -
    mv "$tmp" "$dest"
}
while read -r digest dest; do
    case "$dest" in
        qwen/*) slot=1 ;;
        minilm/*) slot=2 ;;
        vlm/*) slot=3 ;;
        tiktoken/*) continue ;;
        *) exit 2 ;;
    esac
    read -r model revision < <(sed -n "${slot}p" "$here/revisions.txt")
    fetch_checked "https://huggingface.co/$model/resolve/$revision/${dest#*/}" "$dest" "$digest"
done < "$here/models.sha256"
export TIKTOKEN_CACHE_DIR="$DF_ASSETS/tiktoken"
python -c 'import tiktoken; print(tiktoken.get_encoding("cl100k_base").encode("😀"))'
sha256sum -c "$here/models.sha256"
if ! sha256sum --status -c "$here/nltk.sha256" 2>/dev/null; then
    python -m nltk.downloader -d "$DF_ASSETS/nltk_data" stopwords wordnet punkt punkt_tab
fi
sha256sum -c "$here/nltk.sha256"
archive=clickhouse-common-static-25.8.12.129
fetch_checked "https://packages.clickhouse.com/tgz/stable/$archive-amd64.tgz" \
    ch/ch.tgz "$(cut -d' ' -f1 "$here/ch.sha256")"
tar -xzf ch/ch.tgz -C ch --strip-components=3 "$archive/usr/bin/clickhouse"
