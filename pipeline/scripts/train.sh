#!/usr/bin/env bash
# Step 5: identity LoRA with kohya sd-scripts (SDXL, UNet only). Usage: train.sh <id>
set -euo pipefail
R=/workspace/rotn; ID=$1
export HF_HOME=$R/models/.hf-cache HF_HUB_ENABLE_HF_TRANSFER=0   # kohya fetches its tokenizers
DIR=$(ls -d $R/work/${ID}-*); NAME=lora-${ID}; OUT=$DIR/lora; mkdir -p $OUT
# One training at a time per pod (one card each). The lock is taken first and without waiting: two
# lanes that reach this step in the same minute both saw it free, and the second then sat on its GPU
# slot until the first training ended. Exit 75 tells run.sh to come back later.
exec 8>$R/logs/train${ROTN_POD:-}.lock
flock -n 8 || { echo "training lock is held; deferred"; exit 75; }
# The approved hero's face joins the set (hero_set.py), so the lock cannot drift to its lookalikes.
# A set whose mean ArcFace to the hero is under its target is topped up first (dataset.py --topup).
(cd $R/rotn-assets/pipeline/scripts && $R/venv/bin/python dataset.py $ID --topup && $R/venv/bin/python hero_set.py $ID)
cd $R/sd-scripts
$R/venv-train/bin/accelerate launch --num_cpu_threads_per_process 4 --mixed_precision bf16 sdxl_train_network.py \
  --pretrained_model_name_or_path $R/models/checkpoints/realvisxl-v5.0/RealVisXL_V5.0_fp16.safetensors \
  --train_data_dir $DIR/dataset --caption_extension .txt --max_token_length 225 --resolution 1024,1024 \
  --enable_bucket --min_bucket_reso 640 --max_bucket_reso 1536 --bucket_no_upscale \
  --network_module networks.lora --network_dim 32 --network_alpha 16 --network_train_unet_only \
  --optimizer_type AdamW --learning_rate 1e-4 --lr_scheduler cosine_with_restarts --lr_warmup_steps 100 \
  --train_batch_size 2 --max_train_epochs 8 --save_every_n_epochs 2 \
  --mixed_precision bf16 --save_precision fp16 --gradient_checkpointing --sdpa --cache_latents \
  --noise_offset 0.03 --min_snr_gamma 5 --seed 42 \
  --output_dir $OUT --output_name $NAME --save_model_as safetensors --logging_dir $DIR/train-logs
echo "trained $NAME" | tee -a $R/logs/${ID}.log
