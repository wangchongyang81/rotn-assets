# UNKNOWN histogram (identity fields tri-state, 2026-12-11)

Identity fields are present / absent / silent (`pipeline/tools/tristate.py`); only silent is a gap. Explicit fields keep locked / derived_pending_review / UNKNOWN.
**Explicit columns: parked (2026-12-11).** The nude stage is out; the explicit columns are kept as they stand and not filled.

Identity and explicit are separate columns on every row and are never summed.

| character | name | identity present (of 18) | identity absent (of 18) | identity silent: gap (of 18) | explicit UNKNOWN (of 7) | identity fields silent |
|---|---|---|---|---|---|---|
| CH00 | Player | 11 | 4 | 3 | 6 | nose, mouth, hips_thighs |
| CH01 | Mitali | 12 | 3 | 3 | 4 | nose, jaw, identity_props |
| CH02 | Nila | 11 | 4 | 3 | 5 | mouth, hips_thighs, identity_props |
| CH03 | Chandini | 10 | 4 | 4 | 5 | face_geometry, brows, nose, jaw |
| CH04 | Diva | 11 | 3 | 4 | 5 | face_geometry, brows, mouth, hips_thighs |
| CH05 | Vayuni | 10 | 3 | 5 | 4 | brows, nose, jaw, hips_thighs, identity_props |
| CH06 | Jvala | 10 | 3 | 5 | 4 | nose, mouth, jaw, hips_thighs, identity_props |
| CH07 | Ushasvi | 9 | 3 | 6 | 4 | face_geometry, brows, nose, mouth, jaw, hips_thighs |
| CH08 | Prabha | 10 | 4 | 4 | 4 | brows, nose, jaw, hips_thighs |
| CH09 | Raudri | 12 | 2 | 4 | 4 | nose, mouth, hips_thighs, identity_props |
| CH10 | Vidhi | 11 | 3 | 4 | 4 | nose, mouth, hips_thighs, identity_props |
| CH11 | Nishitha | 8 | 4 | 6 | 4 | face_geometry, brows, nose, mouth, jaw, identity_props |
| CH12 | Mahati | 10 | 4 | 4 | 4 | nose, mouth, jaw, hips_thighs |
| CH13 | Gauri | 9 | 4 | 5 | 6 | nose, mouth, jaw, hips_thighs, identity_props |
| CH14 | Rutu | 9 | 3 | 6 | 6 | face_geometry, brows, nose, mouth, jaw, hips_thighs |
| CH15 | Ugra | 10 | 3 | 5 | 4 | brows, mouth, jaw, hips_thighs, identity_props |
| CH16 | Bhavani | 10 | 3 | 5 | 4 | face_geometry, brows, jaw, hips_thighs, identity_props |
| CH17 | Kalyani | 8 | 4 | 6 | 5 | brows, nose, mouth, jaw, hips_thighs, identity_props |
| CH18 | Vama | 10 | 4 | 4 | 5 | brows, nose, jaw, identity_props |
| CH19 | Vrata | 10 | 2 | 6 | 5 | face_geometry, brows, nose, jaw, hips_thighs, identity_props |
| CH20 | Dhata | 10 | 4 | 4 | 4 | brows, mouth, jaw, identity_props |
| CH21 | Arya | 10 | 4 | 4 | 4 | brows, mouth, jaw, hips_thighs |
| CH22 | Maitri | 8 | 4 | 6 | 4 | face_geometry, brows, nose, jaw, hips_thighs, identity_props |
| CH23 | Varuni | 8 | 4 | 6 | 6 | face_geometry, brows, nose, mouth, jaw, identity_props |
| CH24 | Sachi | 11 | 2 | 5 | 5 | brows, nose, mouth, hips_thighs, identity_props |
| CH25 | Bhagya | 10 | 4 | 4 | 4 | brows, nose, jaw, hips_thighs |
| CH26 | Varchas | 8 | 4 | 6 | 5 | brows, nose, mouth, jaw, hips_thighs, identity_props |
| CH27 | Pushpa | 7 | 4 | 7 | 4 | face_geometry, brows, nose, mouth, jaw, hips_thighs, identity_props |
| CH28 | Savitri | 8 | 4 | 6 | 4 | brows, nose, mouth, jaw, hips_thighs, identity_props |
| CH29 | Takshi | 9 | 3 | 6 | 4 | face_geometry, brows, nose, jaw, hips_thighs, identity_props |
| CH30 | Vaishnavi | 8 | 4 | 6 | 4 | face_geometry, brows, nose, jaw, hips_thighs, identity_props |
| CH31 | Vamika | 10 | 4 | 4 | 4 | brows, nose, hips_thighs, identity_props |
| CH32 | Prakriti | 10 | 3 | 5 | 4 | brows, nose, mouth, jaw, hips_thighs |
| CH33 | Vasha | 9 | 4 | 5 | 6 | nose, mouth, jaw, hips_thighs, identity_props |

Column totals, shown separately: identity present 327, identity absent 119, identity silent 166; explicit UNKNOWN 154.
Before the amendment the identity column read 347 UNKNOWN. Of those, 62 are now present (stated in the dossier, mostly height and face details), 119 absent, 166 silent.

Flagged (any identity field silent): 34 of 34.
Every silent field is one of: face_geometry, brows, nose, mouth, jaw, hips_thighs, identity_props. None of marks, tattoos, scars, piercings, height, age, heritage, eyes, hair, skin or build is silent for any character.
The face fields (geometry, brows, nose, mouth, jaw) are carried by the hero image and the LoRA, not by words; a silent face field is a gap only for a pipeline that must describe the face in text.
