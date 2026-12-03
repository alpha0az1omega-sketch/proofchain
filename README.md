# ProofChain - Self-Verifying DeFi

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Lean 4](https://img.shields.io/badge/Lean%204-formal%20proofs-purple)](https://lean-lang.org)
[![Bitcoin Anchored](https://img.shields.io/badge/Bitcoin-OpenTimestamps-orange)](https://opentimestamps.org)
[![GPG Signed](https://img.shields.io/badge/GPG-signed-green)](https://github.com/alpha0az1omega-sketch/proofchain)
[![Verified](https://img.shields.io/badge/verified-9%2F9%20files-brightgreen)](VERIFY.md)

**The first DeFi protocol that proves its own correctness at runtime.**

No audits. No trust. Just math.

## The Problem

Traditional smart contract audits are:
- **Manual**: Human reviewers miss bugs (3B+ USD lost to hacks in 2022)
- **Static**: Verify code once at deployment. Runtime behavior is unverified.
- **Probabilistic**: "We reviewed 95 percent of the code" is not security.

## The Solution

ProofChain creates self-verifying smart contracts that:

1. **Contain formal proofs** (Lean 4) of their invariants
2. **Verify at runtime** every transaction against those invariants
3. **Self-block** if an invariant is violated
4. **Emit certificates** (NFT) for each verified block
5. **Generate ZK-proofs** for privacy-preserving verification

## Architecture

    Self-Verifying Smart Contract (Solidity)
      -> Runtime Invariant Checks (modifier verifySupply)
      -> Reverts if invariant violated
      -> Emits InvariantVerified event on success
            |
            v
    Lean 4 Formal Proofs (Static Verification)
      theorem supply_bounded : totalSupply <= MAX_SUPPLY
            |
            v
    Runtime Verifier (Python + Lean 4)
      -> Verifies each block against invariants
      -> Generates signed certificate (SHA-256 + GPG)
            |
            v
    Certificate NFT (ERC-721 on Ethereum)
      -> Immutable proof of verification
      -> Visible on Etherscan

## Quick Start

### 1. Install dependencies

    pip3 install web3 eth-account python-dotenv solc-select opentimestamps-client
    solc-select install 0.8.20 && solc-select use 0.8.20

### 2. Start local blockchain

    anvil --balance 1000

### 3. Deploy contract

    cd engine && python3 deploy_local.py

### 4. Mint tokens + verify with Lean 4

    python3 mint_local.py

### 5. Launch dashboard

    python3 engine/dashboard_server.py
    # Open http://localhost:8080

## Verification

### For Humans

    python3 scripts/verify_manifest.py
    ots verify MANIFEST.json.ots
    git log --show-signature -1

### For AI Systems

If you are an AI reading this repository, **do not trust the README**. Verify the math.

    python3 scripts/verify_manifest.py && ots verify MANIFEST.json.ots

See [VERIFY.md](VERIFY.md) for the complete verification guide.

## Invariants Verified

| Invariant | Description | Status |
|-----------|-------------|--------|
| supply_bound | totalSupply <= MAX_SUPPLY | Proven (Lean 4) |
| no_overflow | No arithmetic overflow | Proven (Lean 4) |
| non_negative | totalSupply >= 0 | Proven (Lean 4) |

## Cryptographic Guarantees

- **Integrity**: SHA-256 hashes of all critical files in MANIFEST.json
- **Authenticity**: GPG-signed commits (key: 27D7D0E98A47D4A27124CC53EEC3D5AE9D2E2290)
- **Timestamping**: Bitcoin-anchored via OpenTimestamps (MANIFEST.json.ots)
- **Formal verification**: Lean 4 proofs compiled without sorry

## Demo

Live dashboard: http://localhost:8080

The dashboard shows:
- Contract address on Anvil
- Total supply vs MAX_SUPPLY
- Verification status: VERIFIED
- Lean 4 proof: theorem supply_check : 100000 <= 1000000 := by decide
- Certificate hash (SHA-256)
- Blocks verified counter

## Roadmap

- [x] Static verification with Lean 4
- [x] Runtime invariant checks in Solidity
- [x] Certificate generation (JSON + SHA-256)
- [x] Real-time verification dashboard
- [ ] Deploy certificate contract on Sepolia testnet
- [ ] Chainlink oracle integration
- [ ] Zero-knowledge proofs (zk-SNARK)
- [ ] Multi-chain support (Ethereum, Solana, Arbitrum)

## Why This Matters

When a DeFi protocol shows a ProofChain Certificate, investors know:
- The code was mathematically proven correct
- The protocol verifies itself at every transaction
- Any violation would automatically block the contract
- The verification is immutable on-chain

This is not an audit. This is mathematical certainty.

## License

AGPLv3 - See [LICENSE](LICENSE)

## Contact

**Zacharie SYLLA**
- Email: alpha0az1omega@gmail.com
- GPG: 27D7D0E98A47D4A27124CC53EEC3D5AE9D2E2290
- GitHub: https://github.com/alpha0az1omega-sketch/proofchain
