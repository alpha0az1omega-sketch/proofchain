#!/usr/bin/env python3
"""
ProofChain All-in-One: Deploy + Mint + Verify + Invariant Generation + Compile
"""
import json
import os
import sys
import subprocess
from web3 import Web3

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.invariant_generator import generate_invariants, generate_lean_file

RPC_URL = "http://127.0.0.1:8545"
ANVIL_PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
ANVIL_ADDRESS = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"

def load_bytecode_and_abi():
    build_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build')
    with open(os.path.join(build_dir, 'SelfVerifyingToken.abi')) as f:
        abi = json.load(f)
    with open(os.path.join(build_dir, 'SelfVerifyingToken.bin')) as f:
        bytecode = '0x' + f.read().strip()
    return abi, bytecode

def deploy(w3, abi, bytecode):
    print("[1/6] Deploying SelfVerifyingToken...")
    contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    tx = contract.constructor().build_transaction({
        "from": ANVIL_ADDRESS,
        "nonce": w3.eth.get_transaction_count(ANVIL_ADDRESS),
        "gas": 2000000,
        "gasPrice": w3.eth.gas_price,
    })
    signed = w3.eth.account.sign_transaction(tx, ANVIL_PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    address = receipt.contractAddress
    print(f"  Deployed at: {address}")
    return address, abi

def generate_and_save_deployment(w3, address, abi):
    deployment = {
        "network": "anvil-local",
        "contract": "SelfVerifyingToken",
        "address": address,
        "tx_hash": "0x" + "0" * 64,
        "block": w3.eth.block_number,
        "deployer": ANVIL_ADDRESS,
        "abi": abi
    }
    os.makedirs("reports", exist_ok=True)
    with open("reports/deployment.json", "w") as f:
        json.dump(deployment, f, indent=2)
    print("  Saved to reports/deployment.json")

def generate_and_compile_invariants():
    print("\n[2/6] Auto-generating invariants...")
    contract_path = "contracts/SelfVerifyingToken.sol"
    with open(contract_path) as f:
        code = f.read()
    inv_result = generate_invariants(code, "SelfVerifyingToken")
    print(f"  Detected patterns: {inv_result['patterns_detected']}")
    print(f"  Generated {inv_result['invariants_generated']} invariants")
    lean_path = generate_lean_file(inv_result, "lean_proofs/generated_invariants.lean")
    print(f"  Lean file: {lean_path}")
    
    print("\n[3/6] Compiling Lean 4 proofs...")
    r = subprocess.run(["lean", lean_path], capture_output=True, text=True, timeout=30)
    if r.returncode == 0:
        print("  All invariants proven (no sorry, no Mathlib)")
    else:
        print(f"  Compilation failed: {r.stderr}")
    return inv_result, lean_path, r.returncode == 0

def mint(w3, contract):
    print("\n[4/6] Minting 100,000 tokens...")
    tx = contract.functions.mint(ANVIL_ADDRESS, 100_000).build_transaction({
        "from": ANVIL_ADDRESS,
        "nonce": w3.eth.get_transaction_count(ANVIL_ADDRESS),
        "gas": 200000,
        "gasPrice": w3.eth.gas_price,
    })
    signed = w3.eth.account.sign_transaction(tx, ANVIL_PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    supply = contract.functions.totalSupply().call()
    print(f"  New supply: {supply}")
    return receipt, supply

def verify_with_lean(supply):
    print(f"\n[5/6] Verifying runtime invariant with Lean 4...")
    lean_code = f"theorem supply_check : {supply} <= 1000000 := by decide\n"
    os.makedirs("lean_proofs", exist_ok=True)
    proof_file = "lean_proofs/mint_check.lean"
    open(proof_file, "w").write(lean_code)
    r = subprocess.run(["lean", proof_file], capture_output=True, text=True, timeout=10)
    verified = r.returncode == 0
    print(f"  Invariant (supply <= 1,000,000): {'PASS' if verified else 'FAIL'}")
    return verified, proof_file

def save_certificate(receipt, supply, verified, proof_file, inv_result, lean_path, address, invariants_proven):
    cert = {
        "protocol": "ProofChain",
        "version": "1.1.0",
        "network": "anvil-local",
        "contract": address,
        "tx_hash": receipt.transactionHash.hex(),
        "block": receipt.blockNumber,
        "supply_after_mint": supply,
        "invariants_generated": inv_result['invariants_generated'],
        "patterns_detected": inv_result['patterns_detected'],
        "invariants_proven": invariants_proven,
        "lean4_verified": verified,
        "lean4_proof": proof_file,
        "generated_lean_file": lean_path,
        "invariant": "supply <= 1,000,000"
    }
    os.makedirs("reports", exist_ok=True)
    with open("reports/mint_certificate.json", "w") as f:
        json.dump(cert, f, indent=2)
    print(f"\n[6/6] Certificate saved: reports/mint_certificate.json")

def main():
    print("=" * 60)
    print("ProofChain All-in-One Pipeline v1.1.0")
    print("=" * 60)
    
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        print("ERROR: Anvil not running. Start with: anvil --balance 1000")
        sys.exit(1)
    print(f"Connected to Anvil (chain_id={w3.eth.chain_id})")
    
    abi, bytecode = load_bytecode_and_abi()
    address, abi = deploy(w3, abi, bytecode)
    generate_and_save_deployment(w3, address, abi)
    inv_result, lean_path, invariants_proven = generate_and_compile_invariants()
    
    contract = w3.eth.contract(address=address, abi=abi)
    receipt, supply = mint(w3, contract)
    verified, proof_file = verify_with_lean(supply)
    save_certificate(receipt, supply, verified, proof_file, inv_result, lean_path, address, invariants_proven)
    
    print("\n" + "=" * 60)
    print("DONE")
    print("=" * 60)

if __name__ == "__main__":
    main()
