#!/usr/bin/env bash
# Run in a fresh checkout. The generated tables are replaced.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
run_message_study() {
    uv run --no-project --python "${PYTHON_FOR_STUDY:-3.12}" --with numpy==1.26.4 --with scipy==1.15.3 --with python-flint==0.9.0 python -B "$@"
}
sha256sum -c frozen.sha256 predictions.sha256
if [[ "${1:-}" == "--full" ]]; then
    run_message_study train.py
    sha256sum -c frozen.sha256
    run_message_study audit.py
    run_message_study propose.py
    sha256sum -c predictions.sha256
    for step in calibrate_gate upper lower fresh noisy stress ideal tight precision witnesses; do
        echo "Running $step"
        run_message_study "$step.py"
    done
fi
run_message_study window.py
run_message_study checks.py
