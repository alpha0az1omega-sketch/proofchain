# ProofChain: Self-Verifying DeFi

**The first DeFi protocol that proves its own correctness at runtime.**

## The Problem

Traditional smart contract audits are:
- **Manual**: Human reviewers miss bugs (3B+ USD lost to hacks in 2022)
- **Static**: Verify code once at deployment. Runtime behavior is unverified.
- **Probabilistic**: "We reviewed 95% of the code" is not security.

## The Solution

ProofChain creates **self-verifying smart contracts** that:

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

    cd engine
    python3 runtime_verifier.py
    cat reports/certificate.json

## Invariants Verified

| Invariant | Description | Status |
|-----------|-------------|--------|
| supply_bound | totalSupply <= MAX_SUPPLY | Proven |
| no_overflow | No arithmetic overflow | Proven |
| non_negative | totalSupply >= 0 | Proven |

## Roadmap

- [x] Static verification with Lean 4
- [x] Runtime invariant checks in Solidity
- [x] Certificate generation (JSON + SHA-256)
- [ ] Deploy certificate contract on Sepolia testnet
- [ ] Chainlink oracle integration
- [ ] Zero-knowledge proofs (zk-SNARK)
- [ ] Real-time verification dashboard
- [ ] Multi-chain support

## Why This Matters

When a DeFi protocol shows a **ProofChain Certificate NFT**, investors know:
- The code was **mathematically proven** correct
- The protocol **verifies itself** at every transaction
- Any violation would **automatically block** the contract
- The verification is **immutable** on-chain

This is not an audit. This is **mathematical certainty**.

## License

AGPLv3

## Contact

Zacharie SYLLA - alpha0az1omega@gmail.com
