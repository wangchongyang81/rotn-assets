#!/usr/bin/env bash
# An audit run from training set to acceptance read. Usage: labrun.sh <id> <lab name>
# Builds the lab's training set (set2.py; it takes lab/<name>/body or lab/<name>/expr where the lab
# has a set of its own), trains it, puts its saved epochs through the lock test and reads the best
# one with the acceptance checks. Everything is written under work/NN/lab/<name>/ and review/lab-<name>-*;
# no live lock, set or marker is touched (idcheck.py replaces nothing in an audit run).
# Passed through from the caller: ROTN_POD, ROTN_BODY_REPEATS, ROTN_EXPR_REPEATS, ROTN_HERO_REPEATS.
set -uo pipefail
R=/workspace/rotn; S=$R/rotn-assets/pipeline/scripts; ID=$1; export ROTN_LAB=$2
DIR=$(ls -d $R/work/${ID}-*); cd $S
$R/venv/bin/python set2.py $ID || exit 1
until bash train.sh $ID; do
  rc=$?; [ $rc = 75 ] || exit $rc      # 75: the pod's training lock is held; wait for it
  sleep 60
done
$R/venv/bin/python verify.py $ID; echo "labrun: lock test exit $?"
# Where no epoch cleared the face bars the last one is still read, for its body and expressions.
ls $DIR/lab/$ROTN_LAB/lora/rotn*.safetensors > /dev/null 2>&1 || export ROTN_IDCHECK_DRY=$DIR/lab/$ROTN_LAB/lora/lora-${ID}.safetensors
$R/venv/bin/python idcheck.py $ID; echo "labrun: acceptance read exit $?"
