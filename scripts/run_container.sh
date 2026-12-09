#!/bin/bash
set -euo pipefail
project=/projects/academic/courses/cse546f26/averma26/roomguard_visit
existing=/projects/academic/courses/cse546f26/averma26/agent_security
exec apptainer exec --cleanenv --nv \
  --bind "$project:/visit" --bind "$existing:/work:ro" \
  --env PYTHONPATH=/visit/deps:/visit/src \
  --env PYTHONUNBUFFERED=1 --env OMP_NUM_THREADS=4 --env OPENBLAS_NUM_THREADS=4 \
  --env MPLCONFIGDIR=/visit/.mpl \
  --env ENERGYPLUS_ROOT=/visit/vendor/EnergyPlus-26.2.0-4bd7a1f26f-Linux-Ubuntu24.04-x86_64 \
  --pwd /visit /util/software/containers/x86_64/frosty-26.10.1-2.sif "$@"
