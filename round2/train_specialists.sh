#!/bin/bash
# Tek oyun uzmanları: EB = yalnızca 80k batak, EO = yalnızca 80k Oh Hell (uzman oyun düzeyi)
cd "$(dirname "$0")"
printf '%s\n' \
 "bin/ttsim train batak 4 E 80000 models/EB4.bin 74" \
 "bin/ttsim train ohell 4 E 80000 models/EO4.bin 84" \
 "bin/ttsim train batak 3 E 80000 models/EB3.bin 73" \
 "bin/ttsim train ohell 3 E 80000 models/EO3.bin 83" | xargs -P 2 -I{} bash -c '{}'
echo SPEC_DONE
