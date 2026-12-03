#!/usr/bin/env python3
"""
ProofChain Invariant Generator
Analyzes Solidity contracts and proposes invariants based on DeFi patterns.
"""
import re
import json
import os

# Templates d'invariants par pattern
INVARIANT_TEMPLATES = {
    'ERC20_totalSupply': {
        'name': 'totalSupply_equals_sum_balances',
        'description': 'totalSupply equals sum of all balances',
        'lean_template': '''theorem total_supply_equals_balances 
  (totalSupply : Nat) 
  (balances : List Nat)
  (h : totalSupply = balances.sum) :
  totalSupply = balances.sum := h
''',
        'solidity_require': 'require(totalSupply == getSumOfBalances(), "TS-001");'
    },
    'ERC20_maxSupply': {
        'name': 'totalSupply_bounded',
        'description': 'totalSupply never exceeds MAX_SUPPLY',
        'lean_template': '''theorem total_supply_bounded 
  (totalSupply MAX_SUPPLY : Nat)
  (h : totalSupply <= MAX_SUPPLY) :
  totalSupply <= MAX_SUPPLY := h
''',
        'solidity_require': 'require(totalSupply <= MAX_SUPPLY, "TS-002");'
    },
    'ERC20_noOverflow': {
        'name': 'no_arithmetic_overflow',
        'description': 'No arithmetic overflow in transfers',
        'lean_template': '''theorem no_overflow_on_transfer 
  (balance amount : Nat)
  (h : balance >= amount) :
  balance - amount <= balance :=
  Nat.sub_le balance amount
''',
        'solidity_require': 'require(balance >= amount, "OF-001");'
    },
    'ERC721_ownerExists': {
        'name': 'owner_of_nonzero',
        'description': 'ownerOf(tokenId) is never zero address for existing tokens',
        'lean_template': '''theorem owner_of_nonzero 
  (owner : Nat) 
  (tokenId : Nat) 
  (h : owner != 0) :
  owner != 0 := h
''',
        'solidity_require': 'require(ownerOf(tokenId) != address(0), "NFT-001");'
    },
    'Lending_borrowLimit': {
        'name': 'borrowed_le_deposited',
        'description': 'Total borrowed never exceeds total deposited',
        'lean_template': '''theorem borrowed_le_deposited 
  (totalBorrowed totalDeposited : Nat)
  (h : totalBorrowed <= totalDeposited) :
  totalBorrowed <= totalDeposited := h
''',
        'solidity_require': 'require(totalBorrowed <= totalDeposited, "LEND-001");'
    },
    'Lending_collateralRatio': {
        'name': 'collateral_ratio_min',
        'description': 'Collateral ratio stays above minimum',
        'lean_template': '''theorem collateral_ratio_above_min 
  (collateralValue debtValue minRatio : Nat)
  (h_debt : debtValue > 0)
  (h_ratio : (collateralValue * 100) / debtValue >= minRatio) :
  (collateralValue * 100) / debtValue >= minRatio := h_ratio
''',
        'solidity_require': 'require((collateral * 100) / debt >= minRatio, "LEND-002");'
    },
    'Staking_stakedLeBalance': {
        'name': 'staked_le_balance',
        'description': 'Staked amount never exceeds balance',
        'lean_template': '''theorem staked_le_balance 
  (staked balance : Nat)
  (h : staked <= balance) :
  staked <= balance := h
''',
        'solidity_require': 'require(staked <= balance, "STAKE-001");'
    },
    'Generic_monotonicIncrease': {
        'name': 'monotonic_increase',
        'description': 'Counter only increases (e.g., nonce, block number)',
        'lean_template': '''theorem monotonic_increase 
  (old_val new_val : Nat)
  (h : new_val >= old_val) :
  new_val >= old_val := h
''',
        'solidity_require': 'require(newVal >= oldVal, "MONO-001");'
    },
}

def detect_patterns(solidity_code):
    """Detect DeFi patterns in Solidity code"""
    patterns_found = []
    
    # ERC-20 detection
    if re.search(r'function\s+transfer\s*\(', solidity_code):
        patterns_found.append('ERC20_totalSupply')
        patterns_found.append('ERC20_maxSupply')
        patterns_found.append('ERC20_noOverflow')
    
    # ERC-721 detection
    if re.search(r'function\s+ownerOf\s*\(', solidity_code):
        patterns_found.append('ERC721_ownerExists')
    
    # Lending detection
    if re.search(r'(borrow|lend|deposit)', solidity_code, re.IGNORECASE):
        patterns_found.append('Lending_borrowLimit')
        patterns_found.append('Lending_collateralRatio')
    
    # Staking detection
    if re.search(r'(stake|unstake|reward)', solidity_code, re.IGNORECASE):
        patterns_found.append('Staking_stakedLeBalance')
    
    # Generic counters
    if re.search(r'(nonce|blockNumber|counter)', solidity_code, re.IGNORECASE):
        patterns_found.append('Generic_monotonicIncrease')
    
    # MAX_SUPPLY detection
    if re.search(r'MAX_SUPPLY|maxSupply|MAX_TOKENS', solidity_code):
        if 'ERC20_maxSupply' not in patterns_found:
            patterns_found.append('ERC20_maxSupply')
    
    return list(set(patterns_found))

def generate_invariants(solidity_code, contract_name="Unknown"):
    """Generate invariants for a Solidity contract"""
    patterns = detect_patterns(solidity_code)
    
    invariants = []
    for pattern in patterns:
        if pattern in INVARIANT_TEMPLATES:
            template = INVARIANT_TEMPLATES[pattern]
            invariants.append({
                'pattern': pattern,
                'name': template['name'],
                'description': template['description'],
                'lean_code': template['lean_template'],
                'solidity_require': template['solidity_require'],
                'status': 'generated'
            })
    
    return {
        'contract': contract_name,
        'patterns_detected': patterns,
        'invariants_generated': len(invariants),
        'invariants': invariants
    }

def generate_lean_file(invariants, output_path):
    """Generate a single Lean 4 file with all invariants"""
    lean_code = f"""-- Auto-generated by ProofChain Invariant Generator
-- Patterns detected: {', '.join(i['pattern'] for i in invariants['invariants'])}

namespace ProofChain

"""
    for inv in invariants['invariants']:
        lean_code += f"-- Invariant: {inv['name']}\n"
        lean_code += f"-- {inv['description']}\n"
        lean_code += inv['lean_code']
        lean_code += "\n"
    
    lean_code += "end ProofChain\n"
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        f.write(lean_code)
    
    return output_path

if __name__ == '__main__':
    # Test with SelfVerifyingToken
    contract_path = 'contracts/SelfVerifyingToken.sol'
    if os.path.exists(contract_path):
        with open(contract_path) as f:
            code = f.read()
        
        result = generate_invariants(code, "SelfVerifyingToken")
        print(json.dumps(result, indent=2))
        
        # Generate Lean file
        lean_path = generate_lean_file(result, 'lean_proofs/generated_invariants.lean')
        print(f"\nLean file generated: {lean_path}")
    else:
        print(f"Contract not found: {contract_path}")
