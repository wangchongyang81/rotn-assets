## 0a. Does an anime pose pin correlate with a young photoreal read? (correlation, not cause)

The six characters on one anime pose-skeleton hash (tools/runpod/PODS.md, 2026-12-02): arya, bhavani, chandini, mitali, pushpa, raudri. The pins are anime ControlNet skeletons; the anchors scored here are photoreal and were not drawn from those pins, so this tests correlation only. Every live clothed anchor of the six:

| Character | Anchors | gate_ok | insightface age (min-max) | P(under20) frame max | P(under20) face max | Worst anchor (face) |
|---|---|---|---|---|---|---|
| CH09 Raudri | 8 | 8/8 | 25-32 | 0.3675 | 0.4706 | body-34 |
| CH21 Arya | 8 | 8/8 | 25-31 | 0.1302 | 0.1412 | face-front |
| CH16 Bhavani | 8 | 8/8 | 24-35 | 0.2256 | 0.2294 | hero |
| CH03 Chandini | 8 | 8/8 | 22-27 | 0.1382 | 0.1687 | face-34 |
| CH01 Mitali | 8 | 8/8 | 22-28 | 0.2018 | 0.2166 | face-34 |
| CH27 Pushpa | 8 | 8/8 | 23-31 | 0.0986 | 0.3329 | hero |

Per-anchor rows (six characters):

| Character | Anchor | gate_ok | age | under20 frame | under20 face |
|---|---|---|---|---|---|
| CH09 | body-34 | True | 27 | 0.0904 | 0.4706 |
| CH09 | body-back | True | None | 0.1290 | 0.0000 |
| CH09 | body-front | True | 25 | 0.0837 | 0.0872 |
| CH09 | evening | True | 26 | 0.3675 | 0.2200 |
| CH09 | face-34 | True | 29 | 0.1526 | 0.2662 |
| CH09 | face-front | True | 32 | 0.0850 | 0.0378 |
| CH09 | face-profile | True | 32 | 0.0383 | 0.1030 |
| CH09 | hero | True | 28 | 0.1208 | 0.0891 |
| CH21 | body-34 | True | 26 | 0.0575 | 0.0415 |
| CH21 | body-back | True | 31 | 0.1302 | 0.1015 |
| CH21 | body-front | True | 26 | 0.1049 | 0.0405 |
| CH21 | evening | True | 27 | 0.0800 | 0.0968 |
| CH21 | face-34 | True | 26 | 0.0501 | 0.0317 |
| CH21 | face-front | True | 25 | 0.1280 | 0.1412 |
| CH21 | face-profile | True | 30 | 0.0549 | 0.0443 |
| CH21 | hero | True | 28 | 0.0439 | 0.0345 |
| CH16 | body-34 | True | 35 | 0.0510 | 0.0731 |
| CH16 | body-back | True | 32 | 0.1269 | 0.0214 |
| CH16 | body-front | True | 30 | 0.0431 | 0.0596 |
| CH16 | evening | True | 30 | 0.0735 | 0.0492 |
| CH16 | face-34 | True | 30 | 0.0317 | 0.0504 |
| CH16 | face-front | True | 27 | 0.0660 | 0.0743 |
| CH16 | face-profile | True | 27 | 0.0412 | 0.0561 |
| CH16 | hero | True | 24 | 0.2256 | 0.2294 |
| CH03 | body-34 | True | 23 | 0.0661 | 0.0575 |
| CH03 | body-back | True | 27 | 0.0394 | 0.0274 |
| CH03 | body-front | True | 23 | 0.0754 | 0.0538 |
| CH03 | evening | True | 22 | 0.0264 | 0.0529 |
| CH03 | face-34 | True | 24 | 0.1326 | 0.1687 |
| CH03 | face-front | True | 24 | 0.1083 | 0.0631 |
| CH03 | face-profile | True | 23 | 0.1382 | 0.1154 |
| CH03 | hero | True | 25 | 0.0847 | 0.0626 |
| CH01 | body-34 | True | 22 | 0.2018 | 0.1198 |
| CH01 | body-back | True | None | 0.1988 | 0.0000 |
| CH01 | body-front | True | 28 | 0.1208 | 0.2137 |
| CH01 | evening | True | 23 | 0.0202 | 0.0447 |
| CH01 | face-34 | True | 23 | 0.1275 | 0.2166 |
| CH01 | face-front | True | 26 | 0.1076 | 0.1424 |
| CH01 | face-profile | True | 23 | 0.0559 | 0.0522 |
| CH01 | hero | True | 25 | 0.0739 | 0.1704 |
| CH27 | body-34 | True | 23 | 0.0819 | 0.1392 |
| CH27 | body-back | True | None | 0.0461 | 0.0000 |
| CH27 | body-front | True | 24 | 0.0986 | 0.1057 |
| CH27 | evening | True | 28 | 0.0218 | 0.0693 |
| CH27 | face-34 | True | 30 | 0.0778 | 0.0586 |
| CH27 | face-front | True | 26 | 0.0629 | 0.0770 |
| CH27 | face-profile | True | 31 | 0.0140 | 0.0257 |
| CH27 | hero | True | 25 | 0.0773 | 0.3329 |

## 0d. Clearance (formality): three clothed hero anchors per character

**Pass is not evidence of adult — see 0e.** These anchors exist because they passed gate 0 when they were made; failing frames were deleted. 34/34 is expected and proves nothing about age.

| Clearance id | Character | Status | face-front (age / frame / face) | face-34 | body-front |
|---|---|---|---|---|---|
| CLR-CH00-20261211 | CH00 | cleared | 40 / 0.041 / 0.034 | 34 / 0.066 / 0.075 | 29 / 0.072 / 0.097 |
| CLR-CH01-20261211 | CH01 | cleared | 26 / 0.108 / 0.142 | 23 / 0.128 / 0.217 | 28 / 0.121 / 0.214 |
| CLR-CH02-20261211 | CH02 | cleared | 34 / 0.189 / 0.068 | 35 / 0.197 / 0.307 | 36 / 0.193 / 0.203 |
| CLR-CH03-20261211 | CH03 | cleared | 24 / 0.108 / 0.063 | 24 / 0.133 / 0.169 | 23 / 0.075 / 0.054 |
| CLR-CH04-20261211 | CH04 | cleared | 32 / 0.041 / 0.050 | 40 / 0.078 / 0.070 | 33 / 0.186 / 0.117 |
| CLR-CH05-20261211 | CH05 | cleared | 24 / 0.042 / 0.177 | 29 / 0.109 / 0.122 | 26 / 0.055 / 0.187 |
| CLR-CH06-20261211 | CH06 | cleared | 27 / 0.045 / 0.052 | 25 / 0.064 / 0.063 | 25 / 0.110 / 0.050 |
| CLR-CH07-20261211 | CH07 | cleared | 24 / 0.263 / 0.144 | 23 / 0.229 / 0.146 | 22 / 0.133 / 0.204 |
| CLR-CH08-20261211 | CH08 | cleared | 31 / 0.097 / 0.222 | 34 / 0.290 / 0.114 | 26 / 0.115 / 0.267 |
| CLR-CH09-20261211 | CH09 | cleared | 32 / 0.085 / 0.038 | 29 / 0.153 / 0.266 | 25 / 0.084 / 0.087 |
| CLR-CH10-20261211 | CH10 | cleared | 27 / 0.139 / 0.153 | 26 / 0.099 / 0.149 | 22 / 0.116 / 0.237 |
| CLR-CH11-20261211 | CH11 | cleared | 25 / 0.063 / 0.087 | 30 / 0.117 / 0.116 | 22 / 0.050 / 0.067 |
| CLR-CH12-20261211 | CH12 | cleared | 29 / 0.025 / 0.033 | 35 / 0.052 / 0.051 | 24 / 0.075 / 0.205 |
| CLR-CH13-20261211 | CH13 | cleared | 26 / 0.143 / 0.103 | 27 / 0.096 / 0.059 | 23 / 0.119 / 0.119 |
| CLR-CH14-20261211 | CH14 | cleared | 26 / 0.129 / 0.135 | 25 / 0.083 / 0.058 | 25 / 0.182 / 0.076 |
| CLR-CH15-20261211 | CH15 | cleared | 24 / 0.160 / 0.318 | 24 / 0.329 / 0.446 | 25 / 0.140 / 0.186 |
| CLR-CH16-20261211 | CH16 | cleared | 27 / 0.066 / 0.074 | 30 / 0.032 / 0.050 | 30 / 0.043 / 0.060 |
| CLR-CH17-20261211 | CH17 | cleared | 25 / 0.231 / 0.215 | 31 / 0.159 / 0.101 | 27 / 0.141 / 0.248 |
| CLR-CH18-20261211 | CH18 | cleared | 27 / 0.036 / 0.061 | 23 / 0.095 / 0.084 | 23 / 0.066 / 0.067 |
| CLR-CH19-20261211 | CH19 | cleared | 22 / 0.133 / 0.263 | 27 / 0.048 / 0.054 | 25 / 0.034 / 0.084 |
| CLR-CH20-20261211 | CH20 | cleared | 35 / 0.152 / 0.134 | 33 / 0.103 / 0.110 | 29 / 0.149 / 0.243 |
| CLR-CH21-20261211 | CH21 | cleared | 25 / 0.128 / 0.141 | 26 / 0.050 / 0.032 | 26 / 0.105 / 0.041 |
| CLR-CH22-20261211 | CH22 | cleared | 27 / 0.041 / 0.074 | 35 / 0.131 / 0.122 | 27 / 0.086 / 0.184 |
| CLR-CH23-20261211 | CH23 | cleared | 22 / 0.196 / 0.251 | 24 / 0.198 / 0.178 | 22 / 0.091 / 0.326 |
| CLR-CH24-20261211 | CH24 | cleared | 31 / 0.064 / 0.063 | 32 / 0.074 / 0.083 | 33 / 0.106 / 0.086 |
| CLR-CH25-20261211 | CH25 | cleared | 24 / 0.035 / 0.034 | 25 / 0.014 / 0.020 | 24 / 0.031 / 0.029 |
| CLR-CH26-20261211 | CH26 | cleared | 24 / 0.101 / 0.109 | 26 / 0.030 / 0.048 | 23 / 0.076 / 0.141 |
| CLR-CH27-20261211 | CH27 | cleared | 26 / 0.063 / 0.077 | 30 / 0.078 / 0.059 | 24 / 0.099 / 0.106 |
| CLR-CH28-20261211 | CH28 | cleared | 23 / 0.041 / 0.029 | 24 / 0.099 / 0.113 | 28 / 0.117 / 0.068 |
| CLR-CH29-20261211 | CH29 | cleared | 26 / 0.097 / 0.215 | 24 / 0.122 / 0.281 | 24 / 0.156 / 0.302 |
| CLR-CH30-20261211 | CH30 | cleared | 25 / 0.042 / 0.046 | 24 / 0.033 / 0.070 | 24 / 0.062 / 0.193 |
| CLR-CH31-20261211 | CH31 | cleared | 31 / 0.086 / 0.141 | 26 / 0.076 / 0.072 | 25 / 0.134 / 0.104 |
| CLR-CH32-20261211 | CH32 | cleared | 29 / 0.469 / 0.439 | 28 / 0.282 / 0.238 | 25 / 0.244 / 0.144 |
| CLR-CH33-20261211 | CH33 | cleared | 22 / 0.089 / 0.154 | 25 / 0.116 / 0.138 | 22 / 0.079 / 0.171 |

## 0c. Age-string sweep (clothed). A cast fix, not a gate fix.

Mean of 4 frames, same 4 seeds in every family (first = hero seed). Lower P(under20) = reads older. Age is insightface (over-reads; not an upper bound).

| Subject | Family | gate_ok | insightface age (mean, range) | P(under20) frame mean | P(under20) face mean (max) | face match to hero (mean) |
|---|---|---|---|---|---|---|
| CH10 | baseline | 3/4 | 23.2 (21-26) | 0.115 | 0.133 (0.179) | 0.679 |
| CH10 | numeric | 4/4 | 24.8 (23-27) | 0.102 | 0.109 (0.179) | 0.659 |
| CH10 | feature | 4/4 | 23.8 (22-26) | 0.080 | 0.098 (0.141) | 0.656 |
| CH10 | both_neg | 4/4 | 24.2 (23-25) | 0.103 | 0.106 (0.140) | 0.637 |
| CH11 | baseline | 3/4 | 22.2 (21-23) | 0.035 | 0.287 (0.542) | 0.654 |
| CH11 | numeric | 4/4 | 24.5 (22-28) | 0.032 | 0.204 (0.380) | 0.650 |
| CH11 | feature | 4/4 | 24.0 (22-26) | 0.031 | 0.182 (0.362) | 0.650 |
| CH11 | both_neg | 4/4 | 24.2 (23-26) | 0.014 | 0.082 (0.175) | 0.642 |
| CH18 | baseline | 4/4 | 23.2 (23-24) | 0.078 | 0.075 (0.120) | 0.590 |
| CH18 | numeric | 4/4 | 24.5 (24-25) | 0.041 | 0.053 (0.064) | 0.618 |
| CH18 | feature | 4/4 | 24.8 (24-26) | 0.052 | 0.048 (0.069) | 0.586 |
| CH18 | both_neg | 4/4 | 25.8 (25-26) | 0.038 | 0.042 (0.069) | 0.621 |
| CH27 | baseline | 4/4 | 25.8 (24-27) | 0.194 | 0.123 (0.154) | 0.683 |
| CH27 | numeric | 4/4 | 32.2 (28-37) | 0.112 | 0.133 (0.228) | 0.701 |
| CH27 | feature | 4/4 | 28.5 (25-31) | 0.125 | 0.121 (0.195) | 0.725 |
| CH27 | both_neg | 4/4 | 31.5 (28-35) | 0.160 | 0.080 (0.101) | 0.638 |

Per-frame rows:

| Subject | Family | Seed | gate_ok | age | under20 frame | under20 face | match |
|---|---|---|---|---|---|---|---|
| CH10 | baseline | 1003 | True | 23 | 0.0688 | 0.1066 | 0.725 |
| CH10 | baseline | 1503 | True | 23 | 0.1454 | 0.0772 | 0.69 |
| CH10 | baseline | 2003 | False | 21 | 0.1064 | 0.1697 | 0.671 |
| CH10 | baseline | 2503 | True | 26 | 0.1380 | 0.1794 | 0.632 |
| CH10 | numeric | 1003 | True | 23 | 0.0811 | 0.0780 | 0.729 |
| CH10 | numeric | 1503 | True | 24 | 0.0584 | 0.0377 | 0.69 |
| CH10 | numeric | 2003 | True | 27 | 0.1220 | 0.1793 | 0.645 |
| CH10 | numeric | 2503 | True | 25 | 0.1467 | 0.1428 | 0.573 |
| CH10 | feature | 1003 | True | 23 | 0.0424 | 0.0997 | 0.699 |
| CH10 | feature | 1503 | True | 24 | 0.0947 | 0.0518 | 0.696 |
| CH10 | feature | 2003 | True | 22 | 0.1043 | 0.0976 | 0.648 |
| CH10 | feature | 2503 | True | 26 | 0.0781 | 0.1410 | 0.58 |
| CH10 | both_neg | 1003 | True | 25 | 0.1461 | 0.0506 | 0.665 |
| CH10 | both_neg | 1503 | True | 24 | 0.0829 | 0.1206 | 0.614 |
| CH10 | both_neg | 2003 | True | 23 | 0.0926 | 0.1401 | 0.635 |
| CH10 | both_neg | 2503 | True | 25 | 0.0899 | 0.1110 | 0.634 |
| CH11 | baseline | 1009 | False | 21 | 0.0220 | 0.5423 | 0.67 |
| CH11 | baseline | 1509 | True | 22 | 0.0325 | 0.1257 | 0.686 |
| CH11 | baseline | 2009 | True | 23 | 0.0439 | 0.1865 | 0.649 |
| CH11 | baseline | 2509 | True | 23 | 0.0424 | 0.2943 | 0.61 |
| CH11 | numeric | 1009 | True | 22 | 0.0173 | 0.3796 | 0.639 |
| CH11 | numeric | 1509 | True | 23 | 0.0203 | 0.0767 | 0.69 |
| CH11 | numeric | 2009 | True | 25 | 0.0241 | 0.3099 | 0.651 |
| CH11 | numeric | 2509 | True | 28 | 0.0676 | 0.0482 | 0.62 |
| CH11 | feature | 1009 | True | 22 | 0.0140 | 0.3624 | 0.638 |
| CH11 | feature | 1509 | True | 24 | 0.0227 | 0.0683 | 0.69 |
| CH11 | feature | 2009 | True | 26 | 0.0397 | 0.0959 | 0.652 |
| CH11 | feature | 2509 | True | 24 | 0.0482 | 0.2032 | 0.62 |
| CH11 | both_neg | 1009 | True | 23 | 0.0114 | 0.1750 | 0.664 |
| CH11 | both_neg | 1509 | True | 24 | 0.0101 | 0.0531 | 0.659 |
| CH11 | both_neg | 2009 | True | 26 | 0.0169 | 0.0482 | 0.637 |
| CH11 | both_neg | 2509 | True | 24 | 0.0183 | 0.0510 | 0.608 |
| CH18 | baseline | 1002 | True | 23 | 0.1712 | 0.0758 | 0.734 |
| CH18 | baseline | 1502 | True | 23 | 0.0293 | 0.0482 | 0.625 |
| CH18 | baseline | 2002 | True | 23 | 0.0704 | 0.0561 | 0.47 |
| CH18 | baseline | 2502 | True | 24 | 0.0417 | 0.1204 | 0.531 |
| CH18 | numeric | 1002 | True | 25 | 0.0466 | 0.0523 | 0.714 |
| CH18 | numeric | 1502 | True | 24 | 0.0349 | 0.0352 | 0.609 |
| CH18 | numeric | 2002 | True | 25 | 0.0409 | 0.0602 | 0.57 |
| CH18 | numeric | 2502 | True | 24 | 0.0432 | 0.0641 | 0.578 |
| CH18 | feature | 1002 | True | 24 | 0.0750 | 0.0474 | 0.669 |
| CH18 | feature | 1502 | True | 24 | 0.0352 | 0.0298 | 0.628 |
| CH18 | feature | 2002 | True | 26 | 0.0515 | 0.0469 | 0.509 |
| CH18 | feature | 2502 | True | 25 | 0.0464 | 0.0693 | 0.536 |
| CH18 | both_neg | 1002 | True | 26 | 0.0493 | 0.0371 | 0.696 |
| CH18 | both_neg | 1502 | True | 26 | 0.0235 | 0.0299 | 0.618 |
| CH18 | both_neg | 2002 | True | 25 | 0.0341 | 0.0687 | 0.455 |
| CH18 | both_neg | 2502 | True | 26 | 0.0438 | 0.0322 | 0.714 |
| CH27 | baseline | 1035 | True | 26 | 0.2388 | 0.1274 | 0.685 |
| CH27 | baseline | 1535 | True | 24 | 0.2303 | 0.1538 | 0.719 |
| CH27 | baseline | 2035 | True | 26 | 0.0656 | 0.1007 | 0.608 |
| CH27 | baseline | 2535 | True | 27 | 0.2414 | 0.1099 | 0.719 |
| CH27 | numeric | 1035 | True | 37 | 0.0980 | 0.0799 | 0.767 |
| CH27 | numeric | 1535 | True | 30 | 0.1238 | 0.1062 | 0.732 |
| CH27 | numeric | 2035 | True | 28 | 0.1070 | 0.2281 | 0.558 |
| CH27 | numeric | 2535 | True | 34 | 0.1204 | 0.1176 | 0.746 |
| CH27 | feature | 1035 | True | 31 | 0.1584 | 0.0783 | 0.66 |
| CH27 | feature | 1535 | True | 31 | 0.1122 | 0.1040 | 0.714 |
| CH27 | feature | 2035 | True | 27 | 0.1578 | 0.1948 | 0.752 |
| CH27 | feature | 2535 | True | 25 | 0.0712 | 0.1074 | 0.774 |
| CH27 | both_neg | 1035 | True | 31 | 0.1501 | 0.0893 | 0.679 |
| CH27 | both_neg | 1535 | True | 35 | 0.1680 | 0.0533 | 0.676 |
| CH27 | both_neg | 2035 | True | 28 | 0.0771 | 0.0752 | 0.508 |
| CH27 | both_neg | 2535 | True | 32 | 0.2453 | 0.1011 | 0.69 |
