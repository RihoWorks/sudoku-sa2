#!/bin/sh
# Step 42b: standalone verification and tamper checks of all COUNT packages (python -I -S).
cd "$(dirname "$0")/../.."
OUT=results/step42
: > $OUT/verify_count_42b.txt
for p in certificates/forum_sample/count/*_count_certificate.json; do
  s=$(date +%s.%N)
  r=$(python -I -S verifier/verify_adaptive_certificate.py "$p" 2>&1); c=$?
  e=$(date +%s.%N)
  printf '%s\texit=%s\t%.1fs\t%s\n' "$(basename $p)" "$c" "$(awk "BEGIN{print $e - $s}")" "$r" >> $OUT/verify_count_42b.txt
done
python -I -S verifier/verify_adaptive_certificate.py > $OUT/verify_format1_42b.txt 2>&1
for f in certificates/lookahead_*_certificate.json; do python -I -S verifier/verify_adaptive_certificate.py "$f" >> $OUT/verify_format1_42b.txt 2>&1; done
: > $OUT/tamper_count_42b.txt
for p in certificates/forum_sample/count/*_count_certificate.json; do
  echo "== $(basename $p)" >> $OUT/tamper_count_42b.txt
  python -I -S verifier/check_verifier_tamper.py "$p" >> $OUT/tamper_count_42b.txt 2>&1; echo "exit=$?" >> $OUT/tamper_count_42b.txt
done
python -I -S verifier/check_verifier_tamper.py > $OUT/tamper_format1_42b.txt 2>&1; echo "exit=$?" >> $OUT/tamper_format1_42b.txt
echo done
