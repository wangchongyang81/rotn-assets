# QA summary

One row per character; the full records are in `qa/CH##.json`. Face test: mean / lowest / hero match (usable faces of 12) of the retrain's best epoch; bars 0.55 / 0.40 / 0.50 / 9.
Body: the width figure W (chest + waist + hip widths over torso length), first lock -> retrain, with nothing named and with the build named; 0.15 allowed.
Neck: neck length over face height on standing figures; cap 0.68 (0.82 for a long-neck dossier). Expressions: held of eight, first lock -> retrain.

| id | name | lock_version | lock_status | check the retrain missed | retrain face test | body alone | body told | neck | expressions held |
|---|---|---|---|---|---|---|---|---|---|
| CH00 | Player | v2 | approved |  | 0.85 / 0.736 / 0.533 (12) | 2.074 -> 2.091 | 1.938 -> 2.015 | 0.615 -> 0.625 | 2 -> 7 (anger, contempt, joy, laughter, sorrow, surprise, tenderness) |
| CH01 | Mitali | v2 | approved |  | 0.766 / 0.62 / 0.554 (11) | 2.138 -> 2.06 | 2.147 -> 2.099 | 0.48 -> 0.466 | 3 -> 8 (anger, contempt, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH02 | Nila | v2 | approved |  | 0.735 / 0.54 / 0.503 (11) | 2.144 -> 2.115 | 2.132 ->  | 0.485 -> 0.547 | 2 -> 6 (anger, fear, joy, laughter, surprise, tenderness) |
| CH03 | Chandini | v2 | approved |  | 0.683 / 0.576 / 0.567 (9) | 1.932 -> 2.003 | 2.014 -> 2.052 | 0.751 -> 0.738 | 3 -> 7 (anger, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH04 | Diva | v2 | approved |  | 0.816 / 0.757 / 0.521 (12) | 1.97 -> 1.933 | 1.902 -> 1.933 | 0.419 -> 0.402 | 3 -> 6 (anger, joy, laughter, sorrow, surprise, tenderness) |
| CH05 | Vayuni | v2 | approved |  | 0.751 / 0.643 / 0.603 (9) | 1.997 -> 1.955 | 2.067 -> 2.04 | 0.55 -> 0.55 | 3 -> 7 (anger, contempt, fear, joy, laughter, sorrow, tenderness) |
| CH06 | Jvala | v2 | approved |  | 0.682 / 0.568 / 0.532 (10) | 1.976 -> 1.971 | 1.938 -> 2.005 | 0.544 -> 0.516 | 2 -> 7 (anger, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH07 | Ushasvi | v1 | approved_legacy | face test: lowest under 0.40; hero match under 0.50 | 0.669 / 0.335 / 0.469 (10) |  ->  |  ->  |  ->  | 0 -> 0 () |
| CH08 | Prabha | v1 | approved_legacy | face test: hero match under 0.50 | 0.697 / 0.574 / 0.496 (11) |  ->  |  ->  |  ->  | 0 -> 0 () |
| CH09 | Raudri | v1 | approved_legacy | expression check | 0.747 / 0.632 / 0.548 (10) | 2.034 -> 2.035 | 1.949 -> 1.929 | 0.487 -> 0.495 | 4 -> 4 (anger, joy, laughter, tenderness) |
| CH10 | Vidhi | v2 | approved |  | 0.661 / 0.427 / 0.523 (11) | 2.043 -> 2.027 | 2.082 -> 2.154 | 0.615 -> 0.558 | 2 -> 5 (anger, joy, laughter, surprise, tenderness) |
| CH11 | Nishitha | v2 | approved |  | 0.839 / 0.792 / 0.533 (10) | 1.997 -> 1.933 | None -> None | 0.498 -> 0.5 | 2 -> 6 (anger, fear, joy, laughter, sorrow, tenderness) |
| CH12 | Mahati | v1 | approved_legacy | face test: fewer than 9 usable faces of 12 | 0.709 / 0.672 / 0.526 (7) |  ->  |  ->  |  ->  | 0 -> 0 () |
| CH13 | Gauri | v2 | approved |  | 0.762 / 0.627 / 0.54 (11) | 1.901 -> 1.869 | 1.875 -> 1.85 | 0.528 -> 0.565 | 1 -> 5 (fear, joy, laughter, sorrow, surprise) |
| CH14 | Rutu | v2 | approved |  | 0.775 / 0.601 / 0.539 (12) | 2.056 -> 2.115 | 2.202 -> 2.24 | 0.441 -> 0.45 | 2 -> 7 (anger, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH15 | Ugra | v1 | approved_legacy | body check | 0.711 / 0.589 / 0.513 (9) | 2.095 -> 2.158 | 2.262 -> 2.591 | 0.365 -> 0.397 | 3 -> 7 (anger, contempt, joy, laughter, sorrow, surprise, tenderness) |
| CH16 | Bhavani | v1 | approved_legacy | none: the retrain passed every check; the owner chose the first lock because the retrain reads older | 0.681 / 0.59 / 0.528 (11) | 2.022 -> 2.064 | 2.224 -> 2.276 | 0.605 -> 0.552 | 3 -> 7 (anger, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH17 | Kalyani | v2 | approved |  | 0.735 / 0.587 / 0.583 (11) | 1.87 -> 1.986 | 2.098 -> 2.079 | 0.641 -> 0.578 | 3 -> 7 (anger, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH18 | Vama | v1 | approved_legacy | expression check, age check | 0.677 / 0.589 / 0.566 (9) | 2.025 -> 2.099 | 2.099 -> 2.188 | 0.618 -> 0.627 | 4 -> 2 (joy, tenderness) |
| CH19 | Vrata | v2 | approved |  | 0.704 / 0.515 / 0.609 (9) | 2.094 -> 2.168 | 2.215 -> 2.276 | 0.609 -> 0.585 | 6 -> 7 (anger, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH20 | Dhata | v2 | approved |  | 0.726 / 0.564 / 0.579 (10) | 1.929 -> 2.0 | 2.159 -> 2.042 | 0.488 -> 0.497 | 3 -> 6 (anger, fear, joy, laughter, surprise, tenderness) |
| CH21 | Arya | v1 | approved_legacy | face test: lowest under 0.40 | 0.609 / 0.292 / 0.5 (10) |  ->  |  ->  |  ->  | 0 -> 0 () |
| CH22 | Maitri | v1 | approved_legacy | body check | 0.689 / 0.574 / 0.523 (10) | 2.086 -> 2.153 | 2.372 -> 2.693 | 0.557 -> 0.577 | 4 -> 8 (anger, contempt, fear, joy, laughter, sorrow, surprise, tenderness) |
| CH23 | Varuni | v1 | approved_legacy | face test: lowest under 0.40; hero match under 0.50 | 0.563 / 0.374 / 0.461 (10) |  ->  |  ->  |  ->  | 0 -> 0 () |
| CH24 | Sachi | v2 | approved |  | 0.687 / 0.584 / 0.537 (11) | 2.103 -> 2.082 | 2.178 -> 2.127 | 0.562 -> 0.595 | 6 -> 7 (anger, contempt, joy, laughter, sorrow, surprise, tenderness) |
| CH25 | Bhagya | v1 | approved_legacy | face test: lowest under 0.40 | 0.752 / 0.093 / 0.538 (9) |  ->  |  ->  |  ->  | 0 -> 0 () |
| CH26 | Varchas | v2 | approved |  | 0.707 / 0.603 / 0.571 (10) | 1.993 -> 1.94 | 1.953 -> 2.026 | 0.675 -> 0.641 | 2 -> 6 (anger, fear, joy, laughter, surprise, tenderness) |
| CH27 | Pushpa | v2 | approved |  | 0.735 / 0.644 / 0.54 (9) | 2.07 -> 2.117 | 2.22 -> 2.178 | 0.597 -> 0.583 | 2 -> 6 (anger, fear, joy, laughter, surprise, tenderness) |
| CH28 | Savitri | v2 | approved |  | 0.694 / 0.532 / 0.584 (9) | 2.058 -> 2.091 | 2.181 -> 2.27 | 0.559 -> 0.518 | 2 -> 6 (anger, fear, joy, laughter, surprise, tenderness) |
| CH29 | Takshi | v1 | approved_legacy | body check | 0.763 / 0.72 / 0.536 (10) | 2.17 -> 2.188 | 2.181 -> 2.542 | 0.481 -> 0.525 | 1 -> 6 (anger, fear, joy, laughter, surprise, tenderness) |
| CH30 | Vaishnavi | v2 | approved |  | 0.781 / 0.632 / 0.571 (11) | 2.016 -> 1.977 | 1.95 -> 2.034 | 0.606 -> 0.596 | 3 -> 6 (anger, fear, joy, laughter, sorrow, tenderness) |
| CH31 | Vamika | v2 | approved |  | 0.762 / 0.628 / 0.597 (9) | 1.924 -> 1.97 | 2.008 -> 2.098 | 0.456 -> 0.474 | 2 -> 5 (anger, fear, joy, laughter, tenderness) |
| CH32 | Prakriti | v1 | approved_legacy | none: the retrain passed every check; the owner chose the first lock because the retrain reads older | 0.757 / 0.664 / 0.568 (10) | 2.095 -> 2.165 | None -> None | 0.574 -> 0.542 | 2 -> 6 (anger, joy, laughter, sorrow, surprise, tenderness) |
| CH33 | Vasha | v2 | approved |  | 0.792 / 0.688 / 0.509 (10) | 2.043 -> 2.123 | 2.184 -> 2.287 | 0.546 -> 0.554 | 1 -> 7 (anger, fear, joy, laughter, sorrow, surprise, tenderness) |
