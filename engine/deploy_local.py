#!/usr/bin/env python3
"""
ProofChain Local Deployer (Anvil)
Uses Anvil account #0 (1000 ETH) + compiled bytecode from solc.
"""
import json
import os
from web3 import Web3

RPC_URL = "http://127.0.0.1:8545"

# Anvil account #0 (always has 1000 ETH)
ANVIL_PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
ANVIL_ADDRESS = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"

def main():
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    
    if not w3.is_connected():
        print("ERROR: Anvil not running. Start with: anvil --balance 1000")
        exit(1)
    
    print("=" * 60)
    print("ProofChain Local Deployer (Anvil)")
    print("=" * 60)
    print(f"Connected: {RPC_URL}")
    print(f"Deployer: {ANVIL_ADDRESS}")
    
    balance = w3.eth.get_balance(ANVIL_ADDRESS)
    print(f"Balance: {w3.from_wei(balance, 'ether')} ETH")
    
    # Load compiled contract
    build_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build')
    
    with open(os.path.join(build_dir, 'SelfVerifyingToken.abi')) as f:
        abi = json.load(f)
    
    with open(os.path.join(build_dir, 'SelfVerifyingToken.bin')) as f:
        bytecode = '0x' + f.read().strip()
    
    print(f"\nBytecode size: {len(bytecode)} chars")
    print(f"ABI functions: {len(abi)}")
    
    # Deploy
    print("\nDeploying SelfVerifyingToken...")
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
    print(f"Deployed at: {address}")
    print(f"Block: {receipt.blockNumber}")
    
    # Save deployment
    deployment = {
        "network": "anvil-local",
        "contract": "SelfVerifyingToken",
        "address": address,
        "tx_hash": tx_hash.hex(),
        "block": receipt.blockNumber,
        "deployer": ANVIL_ADDRESS,
        "abi": abi
    }
    
    os.makedirs("reports", exist_ok=True)
    with open("reports/deployment.json", "w") as f:
        json.dump(deployment, f, indent=2)
    
    # Verify
    deployed = w3.eth.contract(address=address, abi=abi)
    status = deployed.functions.getVerificationStatus().call()
    supply = deployed.functions.totalSupply().call()
    
    print(f"\nVerification status: {status}")
    print(f"Total supply: {supply}")
    print(f"\nDeployment saved to reports/deployment.json")
    
    return address

if __name__ == "__main__":
    main()
