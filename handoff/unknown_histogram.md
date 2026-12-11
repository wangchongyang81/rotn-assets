# UNKNOWN histogram

Identity and explicit counts are separate columns on every row and are never summed.
Identity fields (18): age, heritage, face_geometry, eyes, brows, nose, mouth, jaw, hair, skin, marks, tattoos, scars, piercings, height, build, hips_thighs, identity_props. Explicit fields (7 per character): breast/chest size, breast/chest shape, body hair, areola, nipples, pubic hair, vulva/labia (penis/testicles for CH00).

| character | name | identity UNKNOWN (of 18) | explicit UNKNOWN (of 7) | identity fields UNKNOWN |
|---|---|---|---|---|
| CH00 | Player | 8 | 6 | nose, mouth, marks, tattoos, scars, piercings, height, hips_thighs |
| CH01 | Mitali | 9 | 4 | nose, mouth, jaw, marks, tattoos, piercings, height, hips_thighs, identity_props |
| CH02 | Nila | 11 | 5 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, hips_thighs, identity_props |
| CH03 | Chandini | 11 | 5 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs |
| CH04 | Diva | 10 | 5 | face_geometry, brows, nose, mouth, jaw, tattoos, scars, piercings, height, hips_thighs |
| CH05 | Vayuni | 10 | 4 | brows, nose, mouth, jaw, marks, tattoos, scars, piercings, hips_thighs, identity_props |
| CH06 | Jvala | 11 | 4 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, piercings, height, hips_thighs, identity_props |
| CH07 | Ushasvi | 10 | 4 | face_geometry, brows, nose, mouth, jaw, tattoos, scars, piercings, height, hips_thighs |
| CH08 | Prabha | 11 | 4 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs |
| CH09 | Raudri | 9 | 4 | brows, nose, mouth, marks, tattoos, piercings, height, hips_thighs, identity_props |
| CH10 | Vidhi | 9 | 4 | brows, nose, mouth, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH11 | Nishitha | 11 | 4 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, identity_props |
| CH12 | Mahati | 9 | 4 | nose, mouth, jaw, hair, marks, tattoos, scars, piercings, hips_thighs |
| CH13 | Gauri | 12 | 6 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH14 | Rutu | 10 | 6 | face_geometry, brows, nose, mouth, jaw, tattoos, scars, piercings, height, hips_thighs |
| CH15 | Ugra | 9 | 4 | brows, mouth, jaw, marks, tattoos, piercings, height, hips_thighs, identity_props |
| CH16 | Bhavani | 11 | 4 | face_geometry, brows, nose, mouth, jaw, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH17 | Kalyani | 12 | 5 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH18 | Vama | 9 | 5 | brows, nose, jaw, marks, tattoos, scars, piercings, height, identity_props |
| CH19 | Vrata | 11 | 5 | face_geometry, brows, nose, mouth, jaw, marks, scars, piercings, height, hips_thighs, identity_props |
| CH20 | Dhata | 9 | 4 | brows, mouth, jaw, marks, tattoos, scars, piercings, height, identity_props |
| CH21 | Arya | 9 | 4 | brows, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs |
| CH22 | Maitri | 12 | 4 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH23 | Varuni | 11 | 6 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, hips_thighs, identity_props |
| CH24 | Sachi | 8 | 5 | brows, nose, mouth, marks, tattoos, piercings, hips_thighs, identity_props |
| CH25 | Bhagya | 11 | 4 | eyes, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs |
| CH26 | Varchas | 11 | 5 | brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH27 | Pushpa | 12 | 4 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH28 | Savitri | 11 | 4 | brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH29 | Takshi | 11 | 4 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, piercings, height, hips_thighs, identity_props |
| CH30 | Vaishnavi | 12 | 4 | face_geometry, brows, nose, mouth, jaw, marks, tattoos, scars, piercings, height, hips_thighs, identity_props |
| CH31 | Vamika | 9 | 4 | brows, nose, mouth, marks, tattoos, scars, piercings, hips_thighs, identity_props |
| CH32 | Prakriti | 8 | 4 | brows, nose, mouth, jaw, tattoos, scars, piercings, hips_thighs |
| CH33 | Vasha | 10 | 6 | brows, nose, mouth, jaw, marks, tattoos, scars, piercings, hips_thighs, identity_props |

Column totals, shown separately: identity 347; explicit 154.

Flagged (any identity UNKNOWN, cannot convert as it stands): 34 of 34.
Caveat on the flag: every character is flagged. The identity UNKNOWNs are mostly fields the dossier never described in words (nose, mouth, jaw, brows, height); face geometry is carried by the hero image and the LoRA, not by a string. Tattoos, scars, marks and piercings read UNKNOWN where the character has none as well as where the dossier is silent, and the lock cards cannot tell the two apart.
