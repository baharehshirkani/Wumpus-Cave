#!/usr/bin/env bash
# run_beam.sh

# --- CONFIGURE THESE ---
PROBLEMS_DIR="problems"
OUTPUT_DIR="My_Problem_Solutions"
SCRIPT="part_f.py"  
ALG="beam"
BW=30000
# ------------------------

mkdir -p "$OUTPUT_DIR"

for i in $(seq -w 0 19); do
  PROBLEM="$PROBLEMS_DIR/problem_f_${i}.txt"
  OUTFILE="$OUTPUT_DIR/solution_f_${i}.txt"
  if [[ -f "$PROBLEM" ]]; then
    echo "[$(date +'%H:%M:%S')] Solving problem_f_${i}.txt → plan_f_${i}.txt"
    python3 "$SCRIPT" "$PROBLEM" --algorithm "$ALG" --beam-width "$BW" \
      > "$OUTFILE"
  else
    echo "  ⚠ Missing: $PROBLEM"
  fi
done

echo "All done. Solutions in $OUTPUT_DIR"
