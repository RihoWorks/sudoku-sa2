#!/bin/sh
# Step 43 (2026-12-01): 9 x 9 regression after the n x n generalization of the verifier.
# Run from the repository root. Output: results/step43/regress_verify_all.txt, regress_tamper.txt
out=results/step43/regress_verify_all.txt
: > "$out"
for f in certificates/*_certificate.json certificates/lifted/*_certificate.json $(find certificates/forum_sample -name "*_certificate.json" | sort); do
  result=$(python -I -S verifier/verify_adaptive_certificate.py "$f" 2>&1 | tail -1)
  echo "$f $result" >> "$out"
done
echo "VALID: $(grep -c ' VALID$' "$out") / $(wc -l < "$out")" >> "$out"
python -I -S verifier/check_verifier_tamper.py certificates/*_certificate.json certificates/lifted/*_certificate.json \
  certificates/forum_sample/count/*_lifted_certificate.json \
  certificates/forum_sample/count/forum1106_197_minus_0_count_certificate.json \
  certificates/forum_sample/count/forum1106_219_minus_59_lowvar_mid_count_certificate.json > results/step43/regress_tamper.txt 2>&1
echo "tamper exit $?" >> results/step43/regress_tamper.txt
