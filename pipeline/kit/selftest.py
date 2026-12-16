"""Self-test for kit.py with the Hub stubbed (no network, no GPU): the registry merge and the pull guard.
Usage: python3 pipeline/kit/selftest.py   (any Python with huggingface_hub; the kit's own: /root/.kitpy/bin/python)"""
import importlib.util, json, os, pathlib, sys, tempfile, time
root = pathlib.Path(tempfile.mkdtemp()); os.environ["ROTN_ROOT"] = str(root)
spec = importlib.util.spec_from_file_location("kit", pathlib.Path(__file__).with_name("kit.py"))
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
ok = lambda c, m: print(("ok   " if c else "FAIL ") + m) or (c or sys.exit(1))
row = lambda n, s: {"name": n, "lora_sha256": s}
base = {"base": {"sha256": "B"}, "characters": {"01": row("a", "1"), "02": row("b", "2"), "03": row("c", "3")}}
# this pod changed 02 and removed 03; meanwhile another pod pushed a new 01 and added 04
mine = json.loads(json.dumps(base)); mine["characters"]["02"] = row("b", "2new"); del mine["characters"]["03"]
remote = json.loads(json.dumps(base)); remote["characters"]["01"] = row("a", "1other"); remote["characters"]["04"] = row("d", "4")
(root / "hub").mkdir(parents=True); kit.KIT.mkdir(parents=True)
(root / "hub" / "registry.json").write_text(json.dumps(mine)); (kit.KIT / "registry.base.json").write_text(json.dumps(base))
rf = root / "remote.json"; rf.write_text(json.dumps(remote))
kit.hf_hub_download = lambda *a, **k: str(rf)
out = json.loads(kit.merge_registry({}))
c = out["characters"]
ok(c["01"]["lora_sha256"] == "1other", "another pod's row for 01 is kept")
ok(c["02"]["lora_sha256"] == "2new", "this pod's change to 02 goes on")
ok("03" not in c, "this pod's removal of 03 goes on")
ok(c["04"]["lora_sha256"] == "4", "another pod's new 04 is kept")
ok(list(c) == sorted(c), "rows sorted")
ok(out["base"] == {"sha256": "B"}, "base untouched when this pod did not change it")
import shutil; shutil.rmtree(root / "hub")             # a clean pod for the guard
# pull guard: a changed file blocks a pull, --discard passes the guard
w = root / "work" / "02-b"; w.mkdir(parents=True); f = w / "x.txt"; f.write_text("one")
st = {"files": {"work/02-b/x.txt": kit.entry(f, kit.sha256(f))}, "chars": {}, "pulled_at": {}}; kit.save_state(st)
kit.deleted_list = lambda: (_ for _ in ()).throw(RuntimeError("reached the Hub"))
try:
    kit.pull(["02"], False); ok(False, "clean pod: guard passes")
except RuntimeError: ok(True, "clean pod: the guard lets the pull through")
time.sleep(0.01); f.write_text("two")
try:
    kit.pull(["02"], False); ok(False, "changed pod is refused")
except SystemExit as e: ok("not pushed" in str(e), f"changed pod is refused ({e})")
try:
    kit.pull(["02"], False, discard=True); ok(False, "discard")
except RuntimeError: ok(True, "--discard lets the pull through")
print("kit selftest: all ok")
