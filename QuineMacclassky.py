"""
Quine-McCluskey Optimization Project
Course: Digital Logic Design- Doctor Sadr

"""

import sys

def get_bin(num, bits):
    return bin(num)[2:].zfill(bits)

def count_ones(binary_str):
    return binary_str.count('1')

def combine_terms(term1, term2):
    diff = 0
    res = []
    for b1, b2 in zip(term1, term2):
        if b1 != b2:
            diff += 1
            res.append('-')
        else:
            res.append(b1)
    if diff == 1:
        return "".join(res)
    return None

def match_minterm(pi, minterm_bin):
    for p, m in zip(pi, minterm_bin):
        if p != '-' and p != m:
            return False
    return True

def format_to_variables(binary_str):
    var_names = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
    result = []
    for i, char in enumerate(binary_str):
        if char == '1':
            result.append(var_names[i])
        elif char == '0':
            result.append(f"{var_names[i]}'")
    return "".join(result) if result else "1"

def quine_mccluskey(num_vars, input_terms, dont_cares, is_pos=False):
    if is_pos:
        maxterms = set(input_terms)
        dt_set = set(dont_cares)
        total_possible_terms = set(range(2 ** num_vars))
        minterms = list(total_possible_terms - maxterms - dt_set)
    else:
        minterms = input_terms

    all_terms = list(set(minterms + dont_cares))
    
    current_group = {}
    for m in all_terms:
        b_str = get_bin(m, num_vars)
        ones = count_ones(b_str)
        if ones not in current_group:
            current_group[ones] = set()
        current_group[ones].add(b_str)
    
    prime_implicants = set()
    
    while True:
        next_group = {}
        combined = set()
        keys = sorted(current_group.keys())
        all_terms_in_current = set().union(*current_group.values())
        
        for i in range(len(keys) - 1):
            g1, g2 = keys[i], keys[i+1]
            if g1 + 1 == g2:
                for t1 in current_group[g1]:
                    for t2 in current_group[g2]:
                        new_term = combine_terms(t1, t2)
                        if new_term:
                            combined.add(t1)
                            combined.add(t2)
                            ones = count_ones(new_term)
                            if ones not in next_group:
                                next_group[ones] = set()
                            next_group[ones].add(new_term)
        
        not_combined = all_terms_in_current - combined
        prime_implicants.update(not_combined)
        
        if not next_group:
            break
        current_group = next_group

    pi_list = sorted(list(prime_implicants))
    minterms_bin = [get_bin(m, num_vars) for m in minterms]
    
    pi_coverage = {pi: set() for pi in pi_list}
    for pi in pi_list:
        for m_bin in minterms_bin:
            if match_minterm(pi, m_bin):
                pi_coverage[pi].add(m_bin)
                
    uncovered_minterms = set(minterms_bin)
    final_expression_terms = set()
    epis = set()
    
    for m_bin in minterms_bin:
        covering_pis = [pi for pi in pi_list if m_bin in pi_coverage[pi]]
        if len(covering_pis) == 1:
            epi = covering_pis[0]
            epis.add(epi)
            final_expression_terms.add(epi)
            uncovered_minterms -= pi_coverage[epi]
            
    while uncovered_minterms:
        best_pi = None
        max_covered = -1
        for pi in pi_list:
            covered_now = len(pi_coverage[pi] & uncovered_minterms)
            if covered_now > max_covered:
                max_covered = covered_now
                best_pi = pi
        
        if max_covered == 0 or best_pi is None:
            break
            
        final_expression_terms.add(best_pi)
        uncovered_minterms -= pi_coverage[best_pi]
            
    return minterms, pi_list, sorted(list(epis)), sorted(list(final_expression_terms))


# --- Interactive Terminal Section with Robust Retry Loops ---
if __name__ == "__main__":
    print("=== Quine-McCluskey Optimization Program ===")
    
    # 1. Loop for number of variables
    while True:
        try:
            num_vars = int(input("Enter number of variables (1-8): "))
            if 1 <= num_vars <= 8:
                break
            print("[ERROR] Out of range. Number of variables must be between 1 and 8.\n")
        except ValueError:
            print("[ERROR] Invalid input. Please enter an integer.\n")
            
    # 2. Loop for expression format
    while True:
        format_choice = input("Enter expression format (SOP or POS): ").strip().upper()
        if format_choice in ["SOP", "POS"]:
            break
        print("[ERROR] Invalid format. You must enter exactly 'SOP' or 'POS'.\n")
    
    is_pos = (format_choice == "POS")
    max_allowed_val = (2 ** num_vars) - 1
    term_type = "Maxterms" if is_pos else "Minterms"
    
    # 3. Loop for main terms and 4. Don't Care terms (Validated together to check conflicts)
    while True:
        # Get main terms
        terms_input = input(f"Enter {term_type} separated by commas (e.g., 1,3,7): ").strip()
        if not terms_input:
            print(f"[ERROR] {term_type} list cannot be empty.\n")
            continue
            
        try:
            input_terms = [int(x.strip()) for x in terms_input.split(',')]
            if any(t < 0 or t > max_allowed_val for t in input_terms):
                print(f"[ERROR] One or more terms are out of bounds for {num_vars} variables (Allowed: 0-{max_allowed_val}).\n")
                continue
        except ValueError:
            print(f"[ERROR] Invalid characters in {term_type}. Only integers and commas are allowed.\n")
            continue
            
        # Get Don't Cares
        dc_input = input("Enter Don't Care terms (press Enter if none): ").strip()
        dont_cares = []
        if dc_input:
            try:
                dont_cares = [int(x.strip()) for x in dc_input.split(',')]
                if any(d < 0 or d > max_allowed_val for d in dont_cares):
                    print(f"[ERROR] One or more Don't Care terms are out of bounds (Allowed: 0-{max_allowed_val}).\n")
                    continue
            except ValueError:
                print("[ERROR] Invalid characters in Don't Cares. Only integers and commas are allowed.\n")
                continue
                
        # 5. Check for overlap/conflict
        overlap = set(input_terms) & set(dont_cares)
        if overlap:
            print(f"[ERROR] Input Conflict: Terms {list(overlap)} cannot be both {term_type} and Don't Care. Please re-enter lists.\n")
            continue
            
        # If all checks pass, break the input loop
        break

    # --- Processing Execution ---
    print("\n" + "="*40)
    print("Processing and Optimizing...")
    print("="*40)
    
    minterms_derived, pis, epis, final_terms = quine_mccluskey(
        num_vars, input_terms, dont_cares, is_pos=is_pos
    )
    
    if is_pos:
        print(f"Derived Minterms from POS: {minterms_derived}")
        
    print("\n1. All Prime Implicants (PI):")
    for item in pis:
        print(f"  {item}  ->  {format_to_variables(item)}")
        
    print("\n2. Essential Prime Implicants (EPI):")
    for item in epis:
        print(f"  {item}  ->  {format_to_variables(item)}")
        
    print("\n3. Chosen Implicants for Minimal Cover (EPIs + Auxiliary PIs):")
    for item in final_terms:
        print(f"  {item}  ->  {format_to_variables(item)}")
        
    final_sop = " + ".join([format_to_variables(item) for item in final_terms])
    print(f"\nFinal Simplified Expression (SOP):\nF = {final_sop}")