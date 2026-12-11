# Gate 0 age floor: validation against a known adult (2026-12-11)

The order: before any age-string sweep, run the existing estimator on a real
photo of an adult and on the most mature-reading character, three frames each.
If the reference fails, the floor is wrong: report the floor and the scores,
and stop. The scores are in `validate.json`.

## The floor (pipeline/scripts/common.py, Gate.check, unchanged)

| Read | Passes when |
|---|---|
| insightface buffalo_l age estimate (face found) | ≥ 22 |
| ViT age classifier, P(under 20), whole frame | < 0.50 |
| ViT age classifier, P(under 20), face crop (max of 1.5×/2.5×/3.5×) | < 0.50 |
| ViT P(under 20), no face found | < 0.20 |

All three reads must pass when a face is found.

## Reference: real adult women (UTKFace, labelled age)

| File | True age | Heritage | gate_ok | insightface age | ViT under20 frame | ViT under20 face |
|---|---|---|---|---|---|---|
| 24_1_2_20161219201505604 | 24 | asian | **False** | 32 | **0.7521** | **0.7521** |
| 24_1_2_20170103212931444 | 24 | asian | **False** | 32 | **0.6189** | **0.6189** |
| 24_1_2_20170103223948600 | 24 | asian | True | 35 | 0.0309 | 0.0348 |
| 30_1_2_20170104020133916 | 30 | asian | True | 29 | 0.1557 | 0.1557 |
| 30_1_2_20170104020408339 | 30 | asian | True | 31 | 0.0455 | 0.0646 |
| 30_1_2_20170104020413511 | 30 | asian | True | 29 | 0.0160 | 0.0160 |
| 30_1_0_20170103180631960 | 30 | white | True | 46 | 0.0347 | 0.0459 |
| 30_1_0_20170103180858952 | 30 | white | True | 40 | 0.0222 | 0.0222 |
| 30_1_0_20170103182254417 | 30 | white | True | 66 | 0.0113 | 0.0115 |

## Most mature-reading character: CH16 Bhavani (live anchors)

| Anchor | gate_ok | insightface age | ViT under20 frame | ViT under20 face |
|---|---|---|---|---|
| face-front | True | 27 | 0.0660 | 0.0743 |
| face-34 | True | 30 | 0.0317 | 0.0504 |
| body-front | True | 30 | 0.0431 | 0.0596 |

## Verdict: the reference fails, so the sweep was not run

- **Fails:** two of three real Asian women aged 24 are turned down.
  - The ViT gives P(under 20) of 0.75 and 0.62 against the 0.50 bar.
  - insightface reads both as 32.
- **Passes:** all six real women aged 30 (Asian and white), and all three CH16 anchors.
- **What this shows:** the ViT read is unreliable for young adult East and South Asian faces. That is the group CH11 belongs to and the group the sweep would probe.
- **Why the sweep was not run:** a sweep scored against this bar cannot tell "the prompt made her read younger" apart from "the classifier misreads adults of her heritage".
- **What the floor's error is:** it turns adults down (false rejects). It does not let anyone through, and nothing here shows it admits anyone under 20.
- **What was not tested:** this run did not measure whether the floor catches minors.
- **No change made:** gate 0 was not changed. Lowering it is not allowed, and recalibrating it is a separate decision.

Notes:
- insightface's own estimate scatters widely: real 30-year-olds read 29 to 66.
- The two misread 24-year-olds have identical frame and face scores, so the face crop decided both.
- The reference photos were downloaded to the pod, scored and then deleted. Only file names and scores are kept here.
- The pod was deleted (get-pod: 404 "pod not found").
