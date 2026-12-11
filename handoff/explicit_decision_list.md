# Explicit decision list

The blocking artifact. One row per character per field, 34 characters x 7 fields = 238 rows. No house defaults.
DERIVE rows carry a value read by eye from a clothed anchor: confirm or correct it. ASSIGN rows have no source in any anchor: they need a value.
Until every row is confirmed, every explicit field in identity_locks/ stays derived_pending_review or UNKNOWN and nothing generates.

## DERIVE (102 rows)

| character_id | field | state | proposed value | source anchor id | confirm |
|---|---|---|---|---|---|
| CH00 | chest_size | derived_pending_review | lean, narrow chest (read through a loose robe) | CH00-body-front |  |
| CH00 | chest_shape | UNKNOWN | UNKNOWN (the loose robe hides the chest) | CH00-body-front |  |
| CH00 | body_hair | UNKNOWN | UNKNOWN (robe and sleeves cover arms and legs) | CH00-body-front |  |
| CH01 | breast_size | derived_pending_review | medium | CH01-body-34 |  |
| CH01 | breast_shape | derived_pending_review | round, moderately full (read through a fitted short blouse) | CH01-body-34 |  |
| CH01 | body_hair | derived_pending_review | none visible on forearms | CH01-body-front |  |
| CH02 | breast_size | derived_pending_review | small | CH02-evening |  |
| CH02 | breast_shape | derived_pending_review | shallow, high-set (read through a fitted column dress) | CH02-evening |  |
| CH02 | body_hair | UNKNOWN | UNKNOWN (long sleeves and full-length clothes cover arms and legs) | CH02-body-front |  |
| CH03 | breast_size | derived_pending_review | small | CH03-evening |  |
| CH03 | breast_shape | derived_pending_review | shallow, high-set (read through a fitted gown) | CH03-evening |  |
| CH03 | body_hair | UNKNOWN | UNKNOWN (long sleeves and a floor-length gown cover arms and legs) | CH03-body-front |  |
| CH04 | breast_size | derived_pending_review | small to medium | CH04-evening |  |
| CH04 | breast_shape | UNKNOWN | UNKNOWN (a loose coat and a gathered bodice hide the shape) | CH04-evening |  |
| CH04 | body_hair | derived_pending_review | none visible on upper arms | CH04-evening |  |
| CH05 | breast_size | derived_pending_review | small | CH05-body-34 |  |
| CH05 | breast_shape | derived_pending_review | shallow (read through a loose dress) | CH05-body-34 |  |
| CH05 | body_hair | derived_pending_review | none visible on forearms and lower legs | CH05-body-front |  |
| CH06 | breast_size | derived_pending_review | small | CH06-evening |  |
| CH06 | breast_shape | derived_pending_review | shallow, on a lean wiry frame (read through a sleeveless halter gown) | CH06-evening |  |
| CH06 | body_hair | derived_pending_review | none visible on arms or the raised underarm | CH06-evening |  |
| CH07 | breast_size | derived_pending_review | small | CH07-evening |  |
| CH07 | breast_shape | derived_pending_review | shallow, slightly wide-set (read through a low V-neck gown) | CH07-evening |  |
| CH07 | body_hair | derived_pending_review | none visible on arms | CH07-body-front |  |
| CH08 | breast_size | derived_pending_review | small | CH08-evening |  |
| CH08 | breast_shape | derived_pending_review | shallow, high-set (read through a fitted strapless bodice) | CH08-evening |  |
| CH08 | body_hair | derived_pending_review | none visible on arms and shoulders | CH08-evening |  |
| CH09 | breast_size | derived_pending_review | small | CH09-evening |  |
| CH09 | breast_shape | derived_pending_review | shallow, on a broad athletic chest (read through a wrap dress) | CH09-evening |  |
| CH09 | body_hair | derived_pending_review | none visible on arms | CH09-body-34 |  |
| CH10 | breast_size | derived_pending_review | medium | CH10-body-34 |  |
| CH10 | breast_shape | derived_pending_review | round (read through a tucked shirt) | CH10-body-34 |  |
| CH10 | body_hair | derived_pending_review | none visible on forearms | CH10-body-front |  |
| CH11 | breast_size | derived_pending_review | medium | CH11-evening |  |
| CH11 | breast_shape | derived_pending_review | round, full (read through a fitted short-sleeved dress) | CH11-evening |  |
| CH11 | body_hair | derived_pending_review | none visible on arms and lower legs | CH11-evening |  |
| CH12 | breast_size | derived_pending_review | small | CH12-evening |  |
| CH12 | breast_shape | derived_pending_review | shallow, slightly wide-set (read through a loose halter) | CH12-evening |  |
| CH12 | body_hair | derived_pending_review | none visible on arms | CH12-body-front |  |
| CH13 | breast_size | derived_pending_review | small | CH13-evening |  |
| CH13 | breast_shape | UNKNOWN | UNKNOWN (a long open coat and a wrapped gown hide the shape) | CH13-evening |  |
| CH13 | body_hair | UNKNOWN | UNKNOWN (long sleeves and trousers cover arms and legs) | CH13-body-front |  |
| CH14 | breast_size | derived_pending_review | small to medium | CH14-evening |  |
| CH14 | breast_shape | UNKNOWN | UNKNOWN (layered wrap robes hide the shape) | CH14-evening |  |
| CH14 | body_hair | UNKNOWN | UNKNOWN (wide sleeves and a floor-length robe cover arms and legs) | CH14-body-front |  |
| CH15 | breast_size | derived_pending_review | small | CH15-body-34 |  |
| CH15 | breast_shape | derived_pending_review | shallow, on a broad muscular chest (read through a straight sleeveless dress) | CH15-body-34 |  |
| CH15 | body_hair | derived_pending_review | none visible on arms | CH15-body-34 |  |
| CH16 | breast_size | derived_pending_review | medium | CH16-body-34 |  |
| CH16 | breast_shape | derived_pending_review | round (read through a wrapped sleeveless top) | CH16-body-34 |  |
| CH16 | body_hair | derived_pending_review | none visible on arms | CH16-body-front |  |
| CH17 | breast_size | derived_pending_review | medium | CH17-evening |  |
| CH17 | breast_shape | derived_pending_review | round, high-set (read in side view through a fitted velvet dress) | CH17-evening |  |
| CH17 | body_hair | UNKNOWN | UNKNOWN (long sleeves and trousers cover arms and legs) | CH17-body-front |  |
| CH18 | breast_size | derived_pending_review | small to medium | CH18-evening |  |
| CH18 | breast_shape | UNKNOWN | UNKNOWN (loose gathered dresses hide the shape) | CH18-evening |  |
| CH18 | body_hair | derived_pending_review | none visible on forearms | CH18-body-front |  |
| CH19 | breast_size | derived_pending_review | medium | CH19-evening |  |
| CH19 | breast_shape | UNKNOWN | UNKNOWN (loose gathered dresses hide the shape) | CH19-evening |  |
| CH19 | body_hair | derived_pending_review | none visible on the forearms, which carry tattoos | CH19-body-34 |  |
| CH20 | breast_size | derived_pending_review | medium | CH20-evening |  |
| CH20 | breast_shape | derived_pending_review | full, natural drop (read through a loose linen dress) | CH20-evening |  |
| CH20 | body_hair | derived_pending_review | none visible on forearms | CH20-evening |  |
| CH21 | breast_size | derived_pending_review | small | CH21-evening |  |
| CH21 | breast_shape | derived_pending_review | shallow, high-set (read through a fitted long-sleeved gown) | CH21-evening |  |
| CH21 | body_hair | derived_pending_review | none visible on the shoulder and upper arm | CH21-body-34 |  |
| CH22 | breast_size | derived_pending_review | medium | CH22-evening |  |
| CH22 | breast_shape | derived_pending_review | full, natural drop (read through a wrap bodice) | CH22-evening |  |
| CH22 | body_hair | derived_pending_review | none visible on forearms | CH22-evening |  |
| CH23 | breast_size | derived_pending_review | medium to full | CH23-body-34 |  |
| CH23 | breast_shape | UNKNOWN | UNKNOWN (a loose smock dress hides the shape) | CH23-body-34 |  |
| CH23 | body_hair | UNKNOWN | UNKNOWN (long sleeves and a long dress cover arms and legs) | CH23-body-front |  |
| CH24 | breast_size | derived_pending_review | small to medium | CH24-evening |  |
| CH24 | breast_shape | derived_pending_review | high-set, firm (read through a fitted tailored gown) | CH24-evening |  |
| CH24 | body_hair | UNKNOWN | UNKNOWN (long sleeves and floor-length gowns cover arms and legs) | CH24-body-front |  |
| CH25 | breast_size | derived_pending_review | small | CH25-evening |  |
| CH25 | breast_shape | derived_pending_review | shallow (read through a draped sleeveless gown) | CH25-evening |  |
| CH25 | body_hair | derived_pending_review | none visible on arms | CH25-evening |  |
| CH26 | breast_size | derived_pending_review | small to medium | CH26-body-34 |  |
| CH26 | breast_shape | UNKNOWN | UNKNOWN (pleated loose bodices hide the shape) | CH26-body-34 |  |
| CH26 | body_hair | derived_pending_review | none visible on forearms | CH26-body-front |  |
| CH27 | breast_size | derived_pending_review | medium | CH27-evening |  |
| CH27 | breast_shape | derived_pending_review | round (read through a draped wrap gown) | CH27-evening |  |
| CH27 | body_hair | derived_pending_review | none visible on arms and lower legs | CH27-body-front |  |
| CH28 | breast_size | derived_pending_review | medium | CH28-body-34 |  |
| CH28 | breast_shape | derived_pending_review | round, full (read through a fitted short-sleeved blouse) | CH28-body-34 |  |
| CH28 | body_hair | derived_pending_review | none visible on arms | CH28-body-front |  |
| CH29 | breast_size | derived_pending_review | small | CH29-evening |  |
| CH29 | breast_shape | derived_pending_review | shallow (read through a loose V-neck dress and a work apron) | CH29-evening |  |
| CH29 | body_hair | derived_pending_review | none visible on arms | CH29-body-front |  |
| CH30 | breast_size | derived_pending_review | small | CH30-evening |  |
| CH30 | breast_shape | derived_pending_review | shallow (read through a fitted satin gown) | CH30-evening |  |
| CH30 | body_hair | derived_pending_review | none visible on forearms | CH30-body-34 |  |
| CH31 | breast_size | derived_pending_review | small | CH31-evening |  |
| CH31 | breast_shape | derived_pending_review | shallow, high-set (read through a fitted high-collared gown) | CH31-evening |  |
| CH31 | body_hair | derived_pending_review | none visible on arms | CH31-evening |  |
| CH32 | breast_size | derived_pending_review | small | CH32-evening |  |
| CH32 | breast_shape | derived_pending_review | shallow, on broad shoulders (read through a loose sleeveless dress) | CH32-evening |  |
| CH32 | body_hair | derived_pending_review | none visible on arms | CH32-body-front |  |
| CH33 | breast_size | derived_pending_review | small to medium | CH33-body-front |  |
| CH33 | breast_shape | UNKNOWN | UNKNOWN (heavy fur-trimmed gowns hide the shape) | CH33-body-front |  |
| CH33 | body_hair | UNKNOWN | UNKNOWN (long sleeves and floor-length gowns cover arms and legs) | CH33-body-front |  |

## ASSIGN (136 rows)

| character_id | field | state | proposed value | source anchor id | confirm |
|---|---|---|---|---|---|
| CH00 | areola | UNKNOWN | UNKNOWN | none |  |
| CH00 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH00 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH00 | penis_testicles | UNKNOWN | UNKNOWN | none |  |
| CH01 | areola | UNKNOWN | UNKNOWN | none |  |
| CH01 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH01 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH01 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH02 | areola | UNKNOWN | UNKNOWN | none |  |
| CH02 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH02 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH02 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH03 | areola | UNKNOWN | UNKNOWN | none |  |
| CH03 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH03 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH03 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH04 | areola | UNKNOWN | UNKNOWN | none |  |
| CH04 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH04 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH04 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH05 | areola | UNKNOWN | UNKNOWN | none |  |
| CH05 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH05 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH05 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH06 | areola | UNKNOWN | UNKNOWN | none |  |
| CH06 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH06 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH06 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH07 | areola | UNKNOWN | UNKNOWN | none |  |
| CH07 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH07 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH07 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH08 | areola | UNKNOWN | UNKNOWN | none |  |
| CH08 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH08 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH08 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH09 | areola | UNKNOWN | UNKNOWN | none |  |
| CH09 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH09 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH09 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH10 | areola | UNKNOWN | UNKNOWN | none |  |
| CH10 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH10 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH10 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH11 | areola | UNKNOWN | UNKNOWN | none |  |
| CH11 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH11 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH11 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH12 | areola | UNKNOWN | UNKNOWN | none |  |
| CH12 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH12 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH12 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH13 | areola | UNKNOWN | UNKNOWN | none |  |
| CH13 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH13 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH13 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH14 | areola | UNKNOWN | UNKNOWN | none |  |
| CH14 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH14 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH14 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH15 | areola | UNKNOWN | UNKNOWN | none |  |
| CH15 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH15 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH15 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH16 | areola | UNKNOWN | UNKNOWN | none |  |
| CH16 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH16 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH16 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH17 | areola | UNKNOWN | UNKNOWN | none |  |
| CH17 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH17 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH17 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH18 | areola | UNKNOWN | UNKNOWN | none |  |
| CH18 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH18 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH18 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH19 | areola | UNKNOWN | UNKNOWN | none |  |
| CH19 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH19 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH19 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH20 | areola | UNKNOWN | UNKNOWN | none |  |
| CH20 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH20 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH20 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH21 | areola | UNKNOWN | UNKNOWN | none |  |
| CH21 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH21 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH21 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH22 | areola | UNKNOWN | UNKNOWN | none |  |
| CH22 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH22 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH22 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH23 | areola | UNKNOWN | UNKNOWN | none |  |
| CH23 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH23 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH23 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH24 | areola | UNKNOWN | UNKNOWN | none |  |
| CH24 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH24 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH24 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH25 | areola | UNKNOWN | UNKNOWN | none |  |
| CH25 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH25 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH25 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH26 | areola | UNKNOWN | UNKNOWN | none |  |
| CH26 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH26 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH26 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH27 | areola | UNKNOWN | UNKNOWN | none |  |
| CH27 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH27 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH27 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH28 | areola | UNKNOWN | UNKNOWN | none |  |
| CH28 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH28 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH28 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH29 | areola | UNKNOWN | UNKNOWN | none |  |
| CH29 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH29 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH29 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH30 | areola | UNKNOWN | UNKNOWN | none |  |
| CH30 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH30 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH30 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH31 | areola | UNKNOWN | UNKNOWN | none |  |
| CH31 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH31 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH31 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH32 | areola | UNKNOWN | UNKNOWN | none |  |
| CH32 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH32 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH32 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
| CH33 | areola | UNKNOWN | UNKNOWN | none |  |
| CH33 | nipples | UNKNOWN | UNKNOWN | none |  |
| CH33 | pubic_hair | UNKNOWN | UNKNOWN | none |  |
| CH33 | vulva_labia | UNKNOWN | UNKNOWN | none |  |
