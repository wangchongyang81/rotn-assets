# Pod recipe — deltas only
status: live
dated: 2026-12-02

PODS owns provisioning, boot, the symlinks and the run. This file holds the four things
that fail without warning and are not obvious from PODS.

- torch 2.8.0+cu128 only. Below 2.8 fails `infer_schema: unsupported type`. Wheel index
  `/whl/cu128`.
- `controlnet_aux` requirements.txt downgrades torch. Re-pin 2.8.0 after installing it.
- `--fp16-unet` always. The checkpoint is 6.6 GB and 8 GB OOMs in fp32.
- `rm -rf` each link target before `ln -sfnT`, then assert `readlink -f` is the volume path.
  `ln -sfn` into an existing dir nests the link.

Also: base image runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04; exec API is 403
on this key, SSH is the route; volume 39dhm3ia6u mounts at /workspace, disk 50-60.

## Dead — do not look for these
`remote-smoke.sh`, `remote-tskel3.sh`, `remote-pskel.sh`, `remote-sheet.sh`. Steps 6-7 of the
old recipe named them. `up-connect.sh` and `remote-*.sh` provisioning are superseded by PODS.
