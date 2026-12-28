#!/usr/bin/env bash
# Linux x86_64, CPython 3.11 and uv. Source the generated activate file afterwards.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$here" rev-parse --show-toplevel)
prefix=$(mktemp -d /tmp/dfpy-XXXXXXXX)
echo "Installing into $prefix"
for name in cpu b53; do
    uv venv --python 3.11 "$prefix/$name"
    py="$prefix/$name/bin/python"
    uv pip install --python "$py" --index https://download.pytorch.org/whl/cpu \
        'torch==2.7.1+cpu' 'torchaudio==2.7.1+cpu' 'torchvision==0.22.1+cpu'
    revision=$(python3 -c 'import json,sys
info = json.load(open(sys.argv[1], encoding="utf-8"))
print(info["base"] if sys.argv[2] == "cpu" else info["cases"]["B53"]["commit"])' "$here/cases.json" "$name")
    source_dir="$prefix/source-$name"
    mkdir "$source_dir"
    git -C "$root" archive "$revision" | tar -xf - -C "$source_dir"
    uv pip install --python "$py" -r "$here/$name-py311.txt" "$source_dir[test]"
    uv pip check --python "$py"
done
cat > "$prefix/activate" <<EOF
source "$prefix/cpu/bin/activate"
export DF_B53_PYTHON="$prefix/b53/bin/python"
export DF_ASSETS="\${DF_ASSETS:-$prefix/assets}"
export NLTK_DATA="\$DF_ASSETS/nltk_data" TIKTOKEN_CACHE_DIR="\$DF_ASSETS/tiktoken"
export PYTHONDONTWRITEBYTECODE=1
EOF
echo "source $prefix/activate"
