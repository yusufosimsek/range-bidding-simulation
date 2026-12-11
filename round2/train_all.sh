#!/bin/bash
# Eğitim bütçeleri: uzman 80k batak + 80k Oh Hell; orta 40k + 40k; amatör 20k hibrit; kontrol uzman-hibrit 80k hibrit
cd "$(dirname "$0")"
jobs=()
for n in 4 3; do
  jobs+=("bin/ttsim train batak $n E 80000 models/E$n.bin 1$n && bin/ttsim train ohell $n E 80000 models/E$n.bin 2$n")
  jobs+=("bin/ttsim train batak $n M 40000 models/M$n.bin 3$n && bin/ttsim train ohell $n M 40000 models/M$n.bin 4$n")
  jobs+=("bin/ttsim train hybrid $n A 20000 models/A$n.bin 5$n")
  jobs+=("bin/ttsim train hybrid $n E 80000 models/EH$n.bin 6$n")
done
printf '%s\n' "${jobs[@]}" | xargs -P 2 -I{} bash -c '{}'
echo TRAIN_DONE
