#!/usr/bin/env python3
import json, os, subprocess
from web3 import Web3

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
    
    amount = 100_000
    print(f"\nMinting {amount} tokens...")
    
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
    print(f"New supply: {new_supply}")
    
    print(f"\nVerifying invariant with Lean 4...")
    lean_code = f"theorem supply_check : {new_supply} <= 1000000 := by decide\n"
    os.makedirs("lean_proofs", exist_ok=True)
    proof_file = "lean_proofs/mint_check.lean"
    open(proof_file, "w").write(lean_code)
    
    r = subprocess.run(["lean", proof_file], capture_output=True, text=True, timeout=10)
    verified = r.returncode == 0
    print(f"Invariant (supply <= 1,000,000): {'PASS' if verified else 'FAIL'}")
    
    status = contract.functions.getVerificationStatus().call()
    print(f"Contract status: {status}")
    
    cert = {
        "protocol": "ProofChain",
        "network": "anvil-local",
        "contract": deployment["address"],
        "tx_hash": tx_hash.hex(),
        "block": receipt.blockNumber,
        "supply_after_mint": new_supply,
        "lean4_verified": verified,
        "lean4_proof": proof_file,
        "invariant": "supply <= 1,000,000"
    }
    
    os.makedirs("reports", exist_ok=True)
    with open("reports/mint_certificate.json", "w") as f:
        json.dump(cert, f, indent=2)
    
    print(f"\nCertificate: reports/mint_certificate.json")

if __name__ == "__main__":
    main()
