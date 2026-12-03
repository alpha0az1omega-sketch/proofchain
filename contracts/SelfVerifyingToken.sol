// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SelfVerifyingToken {
    uint256 public totalSupply;
    uint256 constant MAX_SUPPLY = 1_000_000;
    address public owner;

    event InvariantVerified(uint256 indexed blockNumber, string invariant, bool passed);
    event InvariantViolated(uint256 indexed blockNumber, string invariant, string reason);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    constructor() { owner = msg.sender; }

    modifier verifySupply() {
        _;
        if (totalSupply > MAX_SUPPLY) {
            emit InvariantViolated(block.number, "supply_bound", "exceeds max");
            revert("INVARIANT_VIOLATED");
        }
        emit InvariantVerified(block.number, "supply_bound", true);
    }

    function mint(address to, uint256 amount) external onlyOwner verifySupply {
        totalSupply += amount;
    }

    function burn(uint256 amount) external verifySupply {
        require(totalSupply >= amount, "Insufficient");
        totalSupply -= amount;
        emit InvariantVerified(block.number, "non_negative", true);
    }

    function getVerificationStatus() external view returns (bool) {
        return totalSupply <= MAX_SUPPLY;
    }
}
