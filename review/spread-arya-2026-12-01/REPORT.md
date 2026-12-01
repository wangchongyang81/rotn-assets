# arya — M-spread text trial

Seed 7, CNS 0.97, dpmpp_2m karras 40. Same seed both frames.

| | edge | dark | bot | fill | mean | bytes |
|---|---|---|---|---|---|---|
| before | 8.9 | 66.2 | 1152 | 53.4 | 70.1 | 1357749 |
| after | 11.9 | 66.8 | 1152 | 53.4 | 73.2 | 1483281 |

Gate passed both. Gate cannot see the crotch — eyeball required.

## Eyeball questions
1. Labia parted and readable, or merely thighs apart?
2. Hands between the thighs, or still on thighs/knees?
3. Heels still under the butt (kneel) or feet tucked wide (spread)?

## Contradiction audit — arya
### within positive
- water realm vs dry grassland/dust/heat haze (two settings)
- wax-seal diadem vs bare head
- soft key vs bright even light vs high warm sun
- palms on thighs + hands resting on knees (two positions)
- feet together vs splayed knees; sitting on heels vs 170/662
- contract stole vs completely nude
- film grain vs sharp focus
### within negative
- halo:1.6, halo:1.4, halo (three weights, undefined)
- hands over crotch + clasped hands + hands covering crotch
- close-up x2, cropped feet x2
- anime + anime style; illustration/painting/sketch/lineart
### positive vs negative
- palms on thighs / hands on knees vs hands over crotch
- wax-seal diadem vs circlet, headdress, head ornament
- high warm sun vs heavy shading
- labia/vagina vs hands over crotch

## Cause
`M position legs` named the old kneel geometry. f3ca7e0 moved skels to 'm' (171px splay) and left the text. Text now drags the skeleton back.

## Proposed resolutions
- drop `M position legs`; `M-spread:1.5`
- `hands between the thighs, fingers parting the labia`; drop both thigh/knee phrasings
- neg: drop `hands over crotch`, keep `hidden labia`
- neg: collapse halo to one `(halo:1.6)`
- neg: drop `circlet, headdress, head ornament`; keep `crown, tiara, veil`
- pick one setting per realm; arya keeps water, grassland tail goes
- one lighting clause
- drop `contract stole` or move it to a costume sheet
