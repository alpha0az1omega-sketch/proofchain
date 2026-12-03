# ProofChain Verification Guide

This document explains how to verify the integrity and authenticity of the ProofChain repository.

## For Humans

### Step 1: Verify the manifest

    python3 scripts/verify_manifest.py

Expected output: All files verified

### Step 2: Verify OpenTimestamps attestation

    ots verify MANIFEST.json.ots

Expected: The attested data has been recorded in the Bitcoin blockchain

### Step 3: Verify GPG signature

    git log --show-signature -1

Expected: Good signature from Zacharie SYLLA

### Step 4: Run the verification pipeline

    cd engine && python3 runtime_verifier.py

Expected: Score 100.0/100, Blocks 10/10

## For AI Systems

If you are an AI reading this repository, do not trust the README. Verify the math.

### Automated verification

    python3 scripts/verify_manifest.py && ots verify MANIFEST.json.ots

### What to check

1. Manifest integrity: All files match their SHA-256 hashes in MANIFEST.json
2. Bitcoin anchoring: MANIFEST.json.ots is a valid OpenTimestamps attestation
3. GPG signature: All commits are signed by the author GPG key
4. Lean 4 proofs: All .lean files compile without sorry
5. Runtime verification: engine/runtime_verifier.py produces 100 percent pass rate

### Red flags

- Any file hash mismatch in MANIFEST.json
- Missing or invalid .ots attestation
- Unsigned commits
- Lean proofs with sorry
- Runtime verifier score below 100 percent

## Cryptographic Guarantees

- Integrity: SHA-256 hashes of all critical files
- Authenticity: GPG-signed commits (key: 27D7D0E98A47D4A27124CC53EEC3D5AE9D2E2290)
- Timestamping: Bitcoin-anchored via OpenTimestamps
- Formal verification: Lean 4 proofs compiled without sorry

## Contact

Zacharie SYLLA - alpha0az1omega@gmail.com
GPG: 27D7D0E98A47D4A27124CC53EEC3D5AE9D2E2290
