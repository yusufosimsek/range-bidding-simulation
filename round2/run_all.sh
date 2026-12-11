#!/bin/bash
# Karşılaşma simülasyonları: her yapılandırma 40.000 el. Koltuklar her elde döndürülür.
cd "$(dirname "$0")"
HANDS=${HANDS:-40000}
spec() { case $1 in E) echo "E:models/E$2.bin:t";; M) echo "M:models/M$2.bin:t";; A) echo "A:models/A$2.bin:n";; Eh) echo "E:models/EH$2.bin:n";; esac; }
jobs=()
add() { # add <game> <n> <scoring> <tag> <bots...>
  local g=$1 n=$2 sc=$3 tag=$4; shift 4
  local specs=""; for b in "$@"; do specs="$specs $(spec $b $n)"; done
  local seed=$(echo -n "${g}_${n}_${tag}" | cksum | cut -d" " -f1)
  jobs+=("bin/ttsim run $g $n $HANDS $seed $sc out/runs/${g}_${n}p_${tag}.csv $specs")
}
mkdir -p out/runs
for g in batak ohell hybrid; do
  add $g 4 0 EEEE E E E E; add $g 4 0 MMMM M M M M; add $g 4 0 AAAA A A A A
  add $g 4 0 EMAA E M A A; add $g 4 0 EEMA E E M A; add $g 4 0 EMMA E M M A
  add $g 3 0 EEE E E E;    add $g 3 0 MMM M M M;    add $g 3 0 AAA A A A
  add $g 3 0 EMA E M A;    add $g 3 0 EAA E A A
done
# eski (simetrik) puanlama ile karşılaştırma
add hybrid 4 1 EEEE-old E E E E; add hybrid 3 1 EEE-old E E E; add hybrid 4 1 AAAA-old A A A A
# kontrol: aktarımla öğrenen uzman (E) vs doğrudan hibritte eğitilen uzman (Eh)
add hybrid 4 0 EEEhEh E E Eh Eh; add hybrid 3 0 EEhM E Eh M
printf '%s\n' "${jobs[@]}" | xargs -P 2 -I{} bash -c '{}'
echo RUN_DONE
