#!/usr/bin/env bash
# Supervisor for one provider: rerun `pipeline.py generate` until every
# (molecule, config) network exists, then backfill InChI from PubChem.
#
#   usage:  scripts/run_model.sh <provider>
#   detach: nohup scripts/run_model.sh <provider> >/dev/null 2>&1 &
#   log:    logs/supervisor_<provider>_<TAG>.log   (appended; safe to relaunch)
#
# Activate the Python environment first. Needs `flock` (util-linux).
#
# Defaults cover 11 amino acids without ChemOrigins reference data, with the two
# deep-research report configs. Override with MOLECULES=..., CONFIGS=..., TAG=...
# in the env.
set -u

provider=${1:?usage: scripts/run_model.sh <provider>}
MOLECULES=${MOLECULES:-Asparagine,Aspartate,Cysteine,Glutamine,Isoleucine,Leucine,Lysine,Methionine,Phenylalanine,Tryptophan,Tyrosine}
CONFIGS=${CONFIGS:-deep_research_claudeopus5.5,deep_research_gpt6}
TAG=${TAG:-rest11}
MAX_GENERATE_ATTEMPTS=${MAX_GENERATE_ATTEMPTS:-8}
MAX_INCHI_ATTEMPTS=${MAX_INCHI_ATTEMPTS:-5}

if ! command -v flock >/dev/null; then
    echo "ERROR: flock not found. It is part of util-linux (Linux); on macOS: brew install flock" >&2
    exit 1
fi

# Run from the repository root, wherever the script is called from.
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
mkdir -p logs
exec >>"logs/supervisor_${provider}_${TAG}.log" 2>&1

# One supervisor per provider: a second copy would move the first one's
# in-progress attempt files aside as orphans.
exec 9>"logs/.supervisor_${provider}.lock"
if ! flock -n 9; then
    echo "=== [$(date)] another supervisor already holds the $provider lock, exiting"
    exit 1
fi

export PYTHONUNBUFFERED=1

mols=${MOLECULES//,/ }
cfgs=${CONFIGS//,/ }
total=$(( $(wc -w <<<"$mols") * $(wc -w <<<"$cfgs") ))

# Number of (molecule, config) pairs that have a final (non-attempt) network.
count_done() {
    local n=0 mol cfg
    for mol in $mols; do
        for cfg in $cfgs; do
            compgen -G "outputs/$provider/network_${mol//-/_}_[0-9]*_[0-9]*_${cfg}_run1.json" >/dev/null && n=$((n + 1))
        done
    done
    echo "$n"
}

# Attempt files left by a crashed run have no final file. Move them aside so
# the judge prep (which takes the highest attempt) never picks one up.
move_orphans() {
    local mol cfg f
    for mol in $mols; do
        for cfg in $cfgs; do
            for f in "outputs/$provider/network_${mol//-/_}"_[0-9]*_[0-9]*_"${cfg}"_run1_attempt*.json; do
                [ -e "$f" ] || continue
                if [ ! -e "${f%_attempt*.json}.json" ]; then
                    mkdir -p "outputs_interrupted/$provider"
                    echo "  orphan attempt -> outputs_interrupted/$provider/: $(basename "$f")"
                    mv "$f" "outputs_interrupted/$provider/"
                fi
            done
        done
    done
}

echo "=== [$(date)] SUPERVISOR START $provider | molecules: $MOLECULES | configs: $CONFIGS"

attempt=0
while :; do
    done_n=$(count_done)
    [ "$done_n" -ge "$total" ] && break
    attempt=$((attempt + 1))
    if [ "$attempt" -gt "$MAX_GENERATE_ATTEMPTS" ]; then
        echo "=== [$(date)] SUPERVISOR GAVE UP $provider after $MAX_GENERATE_ATTEMPTS generate attempts (networks: $done_n/$total)"
        exit 1
    fi
    move_orphans
    echo "=== [$(date)] generate attempt $attempt (done: $done_n/$total)"
    python pipeline.py generate --provider "$provider" --molecules "$MOLECULES" --configs "$CONFIGS" --runs 1
    rc=$?
    echo "=== [$(date)] generate attempt $attempt exited rc=$rc (done: $(count_done)/$total)"
    sleep 60
done
echo "=== [$(date)] generate finished: $(count_done)/$total"

inchi_ok=0
for i in $(seq 1 "$MAX_INCHI_ATTEMPTS"); do
    echo "=== [$(date)] inchi attempt $i"
    if python pipeline.py inchi --provider "$provider"; then
        inchi_ok=1
        break
    fi
    sleep 60
done
if [ "$inchi_ok" -ne 1 ]; then
    echo "=== [$(date)] SUPERVISOR FAILED $provider: inchi stage did not complete"
    exit 1
fi

echo "=== [$(date)] SUPERVISOR DONE $provider (networks: $(count_done)/$total)"
