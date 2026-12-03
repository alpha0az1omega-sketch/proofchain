#!/usr/bin/env python3
"""
Mint tokens + auto-generate invariants + verify with Lean 4.
"""
import json
import os
import sys
import subprocess
from web3 import Web3

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.invariant_generator import generate_invariants, generate_lean_file

RPC_URL = "http://127.0.0.1:8545"
ANVIL_PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
ANVIL_ADDRESS = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"

def main():
    with open("reports/deployment.json") as f:
        deployment = json.load(f)
    
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    contract = w3.eth.contract(address=deployment["address"], abi=deployment["abi"])
    
    current_supply = contract.functions.totalSupply().call()
    print(f"Contract: {deployment['address']}")
    print(f"Current supply: {current_supply}")
    
    # Step 1: Auto-generate invariants
    print("\n[1/4] Auto-generating invariants...")
    contract_path = "contracts/SelfVerifyingToken.sol"
    with open(contract_path) as f:
        code = f.read()
    
    inv_result = generate_invariants(code, "SelfVerifyingToken")
    print(f"  Detected patterns: {inv_result['patterns_detected']}")
    print(f"  Generated {inv_result['invariants_generated']} invariants")
    
    # Step 2: Generate Lean file
    print("\n[2/4] Generating Lean 4 proof file...")
    lean_path = generate_lean_file(inv_result, "lean_proofs/generated_invariants.lean")
    print(f"  Lean file: {lean_path}")
    
    # Step 3: Mint tokens
    amount = 100_000
    print(f"\n[3/4] Minting {amount} tokens...")
    
    tx = contract.functions.mint(ANVIL_ADDRESS, amount).build_transaction({
        "from": ANVIL_ADDRESS,
        "nonce": w3.eth.get_transaction_count(ANVIL_ADDRESS),
        "gas": 200000,
        "gasPrice": w3.eth.gas_price,
    })
    
    signed = w3.eth.account.sign_transaction(tx, ANVIL_PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    new_supply = contract.functions.totalSupply().call()
    print(f"  New supply: {new_supply}")
    
    # Step 4: Verify with Lean 4
    print(f"\n[4/4] Verifying invariant with Lean 4...")
    lean_code = f"theorem supply_check : {new_supply} <= 1000000 := by decide\n"
    os.makedirs("lean_proofs", exist_ok=True)
    proof_file = "lean_proofs/mint_check.lean"
    open(proof_file, "w").write(lean_code)
    
    r = subprocess.run(["lean", proof_file], capture_output=True, text=True, timeout=10)
    verified = r.returncode == 0
    print(f"  Invariant (supply <= 1,000,000): {'PASS' if verified else 'FAIL'}")
    
    # Certificate
    cert = {
        "protocol": "ProofChain",
        "version": "1.1.0",
        "network": "anvil-local",
        "contract": deployment["address"],
        "tx_hash": tx_hash.hex(),
        "block": receipt.blockNumber,
        "supply_after_mint": new_supply,
        "invariants_generated": inv_result['invariants_generated'],
        "patterns_detected": inv_result['patterns_detected'],
        "lean4_verified": verified,
        "lean4_proof": proof_file,
        "generated_lean_file": lean_path,
        "invariant": "supply <= 1,000,000"
    }
    
    os.makedirs("reports", exist_ok=True)
    with open("reports/mint_certificate.json", "w") as f:
        json.dump(cert, f, indent=2)
    
    print(f"\nCertificate: reports/mint_certificate.json")
    print(f"Lean proof: {proof_file}")
    print(f"Generated invariants: {lean_path}")

if __name__ == "__main__":
    main()
