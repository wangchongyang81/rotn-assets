# Next session, first box
status: live
dated: 2026-12-02

Print this first. PODS.md owns every step; this file only gates arrival.
No live pod is assumed; id, ip and port change every start.
Verify before any render: `readlink -f` all five /opt/ComfyUI links must read /workspace/comfy;
`grep -c 'CFG=' /workspace/gen.sh` and `grep -c 'SMP=' /workspace/gen.sh` must each print 1
(both sit on line 4 with SCH and STP);
`git show HEAD:tools/parked-anime/prompt-tpose.txt > /workspace/prompt-tpose.txt` then sha256
must equal sha-tpose.txt; `bash /workspace/boot.sh` then poll http 200.
Then PODS: TRIES=1 create, up-connect, provision, render at the P0 pins. Seed 7 is not project-wide.
