#!/bin/bash
# Çıkarımsal istatistik çalışması için veri üretimi.
# Masa düzeni: 1 odak bot (incelenen grup) + referans olarak orta seviye botlar (M).
#
# Çalışma A (bağımsız örneklem): yalnızca aralıklı batak; her grup kendi ellerini oynar (farklı DEALSEED), 40.000 el.
# Çalışma B (eşleştirilmiş): batak, Oh Hell ve aralıklı batak; bütün gruplar aynı elleri oynar (ortak DEALSEED), 20.000 el.
#
# Gruplar:
#   A  = amatör, yalnızca hibritte eğitildi (20k)
#   M  = orta, batak + Oh Hell (40k + 40k)
#   EB = uzman, yalnızca batak (80k)
#   EO = uzman, yalnızca Oh Hell (80k)
#   E  = uzman, batak + Oh Hell (80k + 80k)
#   Eh = uzman, yalnızca hibrit (80k)
cd "$(dirname "$0")"
HA=${HANDS_A:-40000}; HB=${HANDS_B:-20000}
spec() { case $1 in
  A)  echo "A:models/A$2.bin:n:A";;
  M)  echo "M:models/M$2.bin:t:M";;
  EB) echo "E:models/EB$2.bin:t:EB";;
  EO) echo "E:models/EO$2.bin:t:EO";;
  E)  echo "E:models/E$2.bin:t:E";;
  Eh) echo "E:models/EH$2.bin:n:Eh";;
esac; }
ref() { echo "M:models/M$1.bin:t:ref"; }
seed() { echo -n "$1" | cksum | cut -d" " -f1; }
mkdir -p out/study_a out/study_b
jobs=()
for n in 4 3; do
  refs=""; for k in $(seq 2 $n); do refs="$refs $(ref $n)"; done
  for gr in A M EB EO E Eh; do
    jobs+=("DEALSEED=$(seed A_${n}_${gr}) bin/ttsim run hybrid $n $HA $(seed a${n}${gr}) 0 out/study_a/hybrid_${n}p_${gr}.csv $(spec $gr $n)$refs")
    for g in batak ohell hybrid; do
      jobs+=("DEALSEED=$(seed B_${n}) bin/ttsim run $g $n $HB $(seed b${n}${gr}${g}) 0 out/study_b/${g}_${n}p_${gr}.csv $(spec $gr $n)$refs")
    done
  done
done
printf '%s\n' "${jobs[@]}" | xargs -P 2 -I{} bash -c '{}'
echo STUDY_DONE
