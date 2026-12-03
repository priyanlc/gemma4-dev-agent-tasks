# Training pools

Task ids (SWE-rebench instance ids) of the pool each GRPO stage trained on.

| File | Tasks | Used by |
|---|---|---|
| `train31b_s1f.txt` | 76 | 1120b (stage 1) |
| `train31b_1121a.txt` | 77 | 1121a (stage 2) |
| `train31b_1122a.txt` | 164 | 1122a (stage 3) |
| `train31b_1123a.txt` | 199 | 1123a, 1125a (stages 4, 5) |
| `train31b_1126a.txt` | 224 | 1126a (stage 6): the 199 plus `screen1122_new_mixed.txt` (25) |
| `train31b_next_drop21.txt` | 203 | 1126b, 1127a (stages 7, 8): the 224 minus `next_dropped21.txt` |
| `train31b_next_swap21.txt` | 224 | unused alternative: the 203 plus `next_added21.txt` |
