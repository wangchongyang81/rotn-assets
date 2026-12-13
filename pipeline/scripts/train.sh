#!/usr/bin/env bash
# Step 5: identity LoRA with kohya sd-scripts (SDXL, UNet only). Usage: train.sh <id>
set -euo pipefail
R=/workspace/rotn; ID=$1
export HF_HOME=$R/models/.hf-cache HF_HUB_ENABLE_HF_TRANSFER=0   # kohya fetches its tokenizers
DIR=$(ls -d $R/work/${ID}-*); NAME=lora-${ID}; OUT=$DIR/lora; SET=$DIR/dataset; STAGE=${ROTN_STAGE:-1}
# Stage 2 (the identity extension): the same recipe on the face set plus the body and expression
# sets (idset.py), into lora2/. The first lock and its set are not touched.
[ "$STAGE" = 2 ] && { OUT=$DIR/lora2; SET=$DIR/dataset2; }
# An audit run (ROTN_LAB=<name>) trains the set that set2.py wrote to lab/<name>/set into lab/<name>/lora
# and touches nothing else.
LAB=${ROTN_LAB:-}
[ -n "$LAB" ] && { OUT=$DIR/lab/$LAB/lora; SET=$DIR/lab/$LAB/set; }
mkdir -p $OUT
# One training at a time per pod (one card each). The lock is taken first and without waiting: two
# lanes that reach this step in the same minute both saw it free, and the second then sat on its GPU
# slot until the first training ended. Exit 75 tells run.sh to come back later.
exec 8>$R/logs/train${ROTN_POD:-}.lock
flock -n 8 || { echo "training lock is held; deferred"; exit 75; }
# The approved hero's face joins the set (hero_set.py), so the lock cannot drift to its lookalikes.
# A set whose mean ArcFace to the hero is under its target is topped up first (dataset.py --topup).
if [ -n "$LAB" ]; then
  [ -f $SET/set2.json ] || { echo "no lab set; run set2.py with ROTN_LAB=$LAB first"; exit 3; }
elif [ "$STAGE" = 2 ]; then
  # set2.py writes the set: copies, since kohya reads a folder as <repeats>_<name>. The face set keeps
  # its repeats (10, and the hero crop's 100); a body image is seen 6 times an epoch and an expression
  # image 5, so the two new sets together are a third of an epoch and the face stays the larger part.
  # Every caption says what its image shows (set2.py).
  [ -f $DIR/idset/body.json ] && [ -f $DIR/idset/expr.json ] || { echo "no body or expression set"; exit 3; }
  (cd $R/rotn-assets/pipeline/scripts && $R/venv/bin/python set2.py $ID)
else
  (cd $R/rotn-assets/pipeline/scripts && $R/venv/bin/python dataset.py $ID --topup && $R/venv/bin/python hero_set.py $ID)
fi
# ROTN_BASE (a folder under models/checkpoints) trains on another base for a lab rebuild; its one *_fp16.safetensors
# is the single file kohya reads. Unset, the live base.
BASE_FILE=$R/models/checkpoints/realvisxl-v5.0/RealVisXL_V5.0_fp16.safetensors
if [ -n "${ROTN_BASE:-}" ]; then
  [ -n "$LAB" ] || { echo "ROTN_BASE is for lab runs only"; exit 3; }
  set -- $R/models/checkpoints/$ROTN_BASE/*_fp16.safetensors
  [ $# -eq 1 ] && [ -f "$1" ] || { echo "no single fp16 file in models/checkpoints/$ROTN_BASE"; exit 3; }
  BASE_FILE=$1
fi
# Lab-only recipe knobs (full-lock push, owner 2026-12-13): ROTN_LR, ROTN_EPOCHS, ROTN_SAVE_EVERY. Unset, the recipe
# is unchanged; a live (non-lab) training refuses them, so the live recipe cannot drift.
if [ -n "${ROTN_LR:-}${ROTN_EPOCHS:-}${ROTN_SAVE_EVERY:-}" ] && [ -z "$LAB" ]; then echo "ROTN_LR/EPOCHS/SAVE_EVERY are for lab runs only"; exit 3; fi
LR=${ROTN_LR:-1e-4}; EPOCHS=${ROTN_EPOCHS:-8}; EVERY=${ROTN_SAVE_EVERY:-2}
cd $R/sd-scripts
$R/venv-train/bin/accelerate launch --num_cpu_threads_per_process 4 --mixed_precision bf16 sdxl_train_network.py \
  --pretrained_model_name_or_path $BASE_FILE \
  --train_data_dir $SET --caption_extension .txt --max_token_length 225 --resolution 1024,1024 \
  --enable_bucket --min_bucket_reso 640 --max_bucket_reso 1536 --bucket_no_upscale \
  --network_module networks.lora --network_dim 32 --network_alpha 16 --network_train_unet_only \
  --optimizer_type AdamW --learning_rate $LR --lr_scheduler cosine_with_restarts --lr_warmup_steps 100 \
  --train_batch_size 2 --max_train_epochs $EPOCHS --save_every_n_epochs $EVERY \
  --mixed_precision bf16 --save_precision fp16 --gradient_checkpointing --sdpa --cache_latents \
  --noise_offset 0.03 --min_snr_gamma 5 --seed 42 \
  --output_dir $OUT --output_name $NAME --save_model_as safetensors --logging_dir $DIR/train-logs
[ "$STAGE" = 2 ] && [ -z "$LAB" ] && rm -rf $SET
echo "trained $NAME (stage $STAGE${LAB:+, lab $LAB}, base $(basename $BASE_FILE))" | tee -a $R/logs/${ID}.log
