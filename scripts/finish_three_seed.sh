#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python=${PYTHON:-python}
"$python" scripts/audit_recovery_three_seed.py > results/recovery_audit102d.log
"$python" scripts/validate.py > results/validation102d.log
"$python" scripts/analyze.py > results/analysis102d.log
"$python" scripts/truncation_sensitivity.py > results/sensitivity102d.log
"$python" scripts/publish_three_seed.py > results/publication102d.log
"$python" scripts/blog_three_seed.py > results/blog102d.log
"$python" scripts/plot_sensitivity_three_seed.py
"$python" - <<'PY'
from pathlib import Path
r=Path('.');p=r/'figures/colab_run.txt'
p.write_text('FIRST ALLOCATION: full seed 33 and interrupted LoRA\n'+(r/'results/recovery_archive/colab102d_run102d.log').read_text()+'\nREPLACEMENT: reconstructed LoRA seed 33\n'+(r/'results/colab102d_run102d.log').read_text())
PY
"$python" scripts/release_check_three_seed.py > results/release_checks102d.log
