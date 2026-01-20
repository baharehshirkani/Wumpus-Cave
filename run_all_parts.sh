#!/bin/bash

# Configuration
PROBLEMS_DIR="problems"
OUTPUT_DIR="My_Problem_Solutions"

# Part F specific configuration (beam search)
BEAM_SCRIPT="part_f.py"
BEAM_ALG="beam"
BEAM_WIDTH=30000

# Function to run parts a and b
run_parts_a_b() {
    echo "$(date): Running parts A and B..."
    python3 parta_a_b.py
    echo "$(date): Parts A and B completed"
}

# Function to run part c
run_part_c() {
    echo "$(date): Running part C..."
    python3 part_c.py
    echo "$(date): Part C completed"
}

# Function to run part d
run_part_d() {
    echo "$(date): Running part D..."
    python3 part_d.py
    echo "$(date): Part D completed"
}

# Function to run part e
run_part_e() {
    echo "$(date): Running part E..."
    python3 part_e.py
    echo "$(date): Part E completed"
}

# Function to run part f (beam search on all 20 problems)
run_part_f() {
    echo "$(date): Starting part F (beam search) on all 20 problems..."
    
    for i in $(seq -w 00 19); do
        input_file="${PROBLEMS_DIR}/problem_f_${i}.txt"
        output_file="${OUTPUT_DIR}/solution_f_${i}.txt"
        
        if [[ -f "$input_file" ]]; then
            echo "$(date): Processing problem_f_${i}.txt..."
            python3 "$BEAM_SCRIPT" "$input_file" --algorithm "$BEAM_ALG" --beam-width "$BEAM_WIDTH" > "$output_file"
            echo "$(date): Completed problem_f_${i}.txt -> solution_f_${i}.txt"
        else
            echo "$(date): Warning: $input_file not found, skipping..."
        fi
    done
    
    echo "$(date): Part F (beam search) completed"
}

# Main execution logic
case "${1:-all}" in
    "a"|"b"|"ab")
        run_parts_a_b
        ;;
    "c")
        run_part_c
        ;;
    "d")
        run_part_d
        ;;
    "e")
        run_part_e
        ;;
    "f")
        run_part_f
        ;;
    "all")
        echo "$(date): Running all parts (A through F)..."
        run_parts_a_b
        run_part_c
        run_part_d
        run_part_e
        run_part_f
        echo "$(date): All parts completed!"
        ;;
    *)
        echo "Usage: $0 [a|b|ab|c|d|e|f|all]"
        echo "  a|b|ab  - Run parts A and B"
        echo "  c       - Run part C"
        echo "  d       - Run part D"
        echo "  e       - Run part E"
        echo "  f       - Run part F (beam search on all 20 problems)"
        echo "  all     - Run all parts (default)"
        exit 1
        ;;
esac