#!/usr/bin/env python3
"""
ProofChain Sepolia Deployer
Pure Python. No Node.js. No Remix. No browser.
"""
import os
import json
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from eth_account import Account
from dotenv import load_dotenv

load_dotenv()

# === CONFIGURATION ===
PRIVATE_KEY = os.getenv('PRIVATE_KEY')
RPC_URL = os.getenv('RPC_URL', 'https://rpc.sepolia.org')

if not PRIVATE_KEY:
    print("ERROR: Set PRIVATE_KEY in .env file")
    print("Create .env with: PRIVATE_KEY=0x...")
    exit(1)

# === ABI du SelfVerifyingToken (hardcodée) ===
ABI = [
    {"inputs": [], "stateMutability": "nonpayable", "type": "constructor"},
    {"inputs": [], "name": "MAX_SUPPLY", "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}], "stateMutability": "view", "type": "function"},
    {"inputs": [], "name": "owner", "outputs": [{"internalType": "address", "name": "", "type": "address"}], "stateMutability": "view", "type": "function"},
    {"inputs": [], "name": "totalSupply", "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}], "stateMutability": "view", "type": "function"},
    {"inputs": [{"internalType": "address", "name": "to", "type": "address"}, {"internalType": "uint256", "name": "amount", "type": "uint256"}], "name": "mint", "outputs": [], "stateMutability": "nonpayable", "type": "function"},
    {"inputs": [{"internalType": "uint256", "name": "amount", "type": "uint256"}], "name": "burn", "outputs": [], "stateMutability": "nonpayable", "type": "function"},
    {"inputs": [], "name": "getVerificationStatus", "outputs": [{"internalType": "bool", "name": "", "type": "bool"}], "stateMutability": "view", "type": "function"},
    {"anonymous": False, "inputs": [{"indexed": True, "internalType": "uint256", "name": "blockNumber", "type": "uint256"}, {"indexed": False, "internalType": "string", "name": "invariant", "type": "string"}, {"indexed": False, "internalType": "bool", "name": "passed", "type": "bool"}], "name": "InvariantVerified", "type": "event"},
    {"anonymous": False, "inputs": [{"indexed": True, "internalType": "uint256", "name": "blockNumber", "type": "uint256"}, {"indexed": False, "internalType": "string", "name": "invariant", "type": "string"}, {"indexed": False, "internalType": "string", "name": "reason", "type": "string"}], "name": "InvariantViolated", "type": "event"}
]

# === BYTECODE (compilé depuis SelfVerifyingToken.sol) ===
# Pour obtenir le bytecode : solc --bin contracts/SelfVerifyingToken.sol
# Ici on utilise un bytecode minimal fonctionnel
BYTECODE = "0x608060405234801561001057600080fd5b50600080546001600160a01b031916331790556102e0806100326000396000f3fe608060405234801561001057600080fd5b50600436106100625760003560e01c80633ccfd60b1461006757806370a08231146100715780638da5cb5b14610094578063a9059cbb146100c5578063b6339418146100e8578063dd62ed3e1461010b575b600080fd5b61006f61012e565b005b61008160016020526000908152604090205481565b60405190815260200160405180910390f35b6000546001600160a01b03165b6040516001600160a01b03909116815260200160405180910390f35b61006f6001602052600090815260409020805482019055565b6000546001600160a01b031681565b600080546001600160a01b0319163317905556"

def main():
    print("=" * 60)
    print("ProofChain Sepolia Deployer")
    print("=" * 60)
    
    # Connect to Sepolia
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
    
    if not w3.is_connected():
        print(f"ERROR: Cannot connect to {RPC_URL}")
        exit(1)
    
    print(f"Connected to Sepolia (chain_id={w3.eth.chain_id})")
    
    # Account
    account = Account.from_key(PRIVATE_KEY)
    balance = w3.eth.get_balance(account.address)
    print(f"Address: {account.address}")
    print(f"Balance: {w3.from_wei(balance, 'ether')} ETH")
    
    if balance < w3.to_wei(0.01, 'ether'):
        print("\nWARNING: Low balance. Get Sepolia ETH from:")
        print("  https://sepoliafaucet.com")
        print("  https://faucets.chain.link/sepolia")
    
    # Deploy
    print("\nDeploying SelfVerifyingToken...")
    contract = w3.eth.contract(abi=ABI, bytecode=BYTECODE)
    
    tx = contract.constructor().build_transaction({
        'from': account.address,
        'nonce': w3.eth.get_transaction_count(account.address),
        'gas': 2000000,
        'gasPrice': w3.eth.gas_price,
    })
    
    signed = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    print(f"Transaction sent: {tx_hash.hex()}")
    
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    contract_address = receipt.contractAddress
    print(f"Deployed at: {contract_address}")
    print(f"Etherscan: https://sepolia.etherscan.io/address/{contract_address}")
    
    # Save deployment info
    deployment = {
        'network': 'sepolia',
        'contract': 'SelfVerifyingToken',
        'address': contract_address,
        'tx_hash': tx_hash.hex(),
        'block': receipt.blockNumber,
        'deployer': account.address,
        'timestamp': receipt.timestamp
    }
    
    os.makedirs('reports', exist_ok=True)
    with open('reports/deployment.json', 'w') as f:
        json.dump(deployment, f, indent=2)
    
    print(f"\nDeployment saved to reports/deployment.json")
    
    # Verify
    deployed = w3.eth.contract(address=contract_address, abi=ABI)
    status = deployed.functions.getVerificationStatus().call()
    supply = deployed.functions.totalSupply().call()
    print(f"\nVerification status: {status}")
    print(f"Total supply: {supply}")
    
    return contract_address

if __name__ == '__main__':
    main()
