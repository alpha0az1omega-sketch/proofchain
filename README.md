# ProofChain

Self-verifying smart contracts with automated formal verification.

## What it does

ProofChain analyzes Solidity contracts, detects DeFi-specific patterns (ERC-20, ERC-721, lending, staking), generates formal invariants in Lean 4, and verifies them at runtime.

Each transaction is checked against proven invariants. If an invariant is violated, the contract reverts. A cryptographic certificate (SHA-256 + GPG signature) is emitted for each verified block.

## Architecture

    Solidity contract -> solc -> Anvil (local chain)
        |
        v
    Python + web3.py (deployment + minting)
        |
        v
    Invariant generator (pattern detection)
        |
        v
    Lean 4 proof generation + compilation
        |
        v
    Runtime verification + certificate emission
        |
        v
    Dashboard (real-time status)

## Quick start

### Requirements

- Python 3.11+
- Lean 4 (elan)
- Foundry (anvil)
- solc 0.8.20

### Install

    pip3 install web3 eth-account python-dotenv solc-select opentimestamps-client
    solc-select install 0.8.20 && solc-select use 0.8.20

### Run

    anvil --balance 1000
    python3 engine/run_all.py
    python3 engine/dashboard_server.py

Open http://localhost:8080

## Invariants

The generator detects these patterns:

| Pattern | Invariant | Solidity require |
|---------|-----------|------------------|
| ERC-20 totalSupply | totalSupply = sum(balances) | require(totalSupply == getSumOfBalances()) |
| ERC-20 maxSupply | totalSupply <= MAX_SUPPLY | require(totalSupply <= MAX_SUPPLY) |
| ERC-20 noOverflow | balance >= amount | require(balance >= amount) |
| ERC-721 ownerExists | ownerOf(token) != 0 | require(ownerOf(tokenId) != address(0)) |
| Lending borrowLimit | totalBorrowed <= totalDeposited | require(totalBorrowed <= totalDeposited) |
| Lending collateralRatio | (collateral * 100) / debt >= minRatio | require((collateral * 100) / debt >= minRatio) |
| Staking stakedLeBalance | staked <= balance | require(staked <= balance) |
| Generic monotonic | newVal >= oldVal | require(newVal >= oldVal) |

Generated Lean 4 theorems compile without sorry and without Mathlib.

## Verification

    python3 scripts/verify_manifest.py
    ots verify MANIFEST.json.ots
    git log --show-signature -1

## Project structure

    proofchain/
    ├── contracts/          # Solidity smart contracts
    ├── engine/             # Python pipeline
    ├── lean_proofs/        # Generated Lean 4 proofs
    ├── reports/            # Certificates + deployment info
    ├── scripts/            # Verification scripts
    ├── dashboard.html      # Web dashboard
    ├── MANIFEST.json       # SHA-256 hashes
    ├── MANIFEST.json.ots   # Bitcoin timestamp
    ├── LICENSE             # AGPLv3
    └── VERIFY.md           # Verification guide

## License

AGPLv3. See LICENSE.

## Author

Zacharie SYLLA <alpha0az1omega@gmail.com>

GPG: 27D7D0E98A47D4A27124CC53EEC3D5AE9D2E2290
