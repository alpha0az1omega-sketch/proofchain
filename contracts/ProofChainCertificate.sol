// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ProofChainCertificate {
    uint256 private _tokenIdCounter;
    
    struct AuditReport {
        address project;
        string ipfsHash;
        uint256 securityScore;
        uint256 timestamp;
        bool isValid;
    }
    
    mapping(uint256 => AuditReport) public certificates;
    mapping(address => uint256[]) public projectCertificates;
    
    event CertificateIssued(uint256 indexed tokenId, address indexed project, uint256 score);
    event CertificateRevoked(uint256 indexed tokenId);
    
    function issueCertificate(
        address _project, 
        string memory _ipfsHash, 
        uint256 _score
    ) external returns (uint256) {
        require(_score <= 100, "Score must be <= 100");
        
        _tokenIdCounter++;
        uint256 newTokenId = _tokenIdCounter;
        
        certificates[newTokenId] = AuditReport({
            project: _project,
            ipfsHash: _ipfsHash,
            securityScore: _score,
            timestamp: block.timestamp,
            isValid: true
        });
        
        projectCertificates[_project].push(newTokenId);
        emit CertificateIssued(newTokenId, _project, _score);
        
        return newTokenId;
    }
    
    function verifyCertificate(uint256 _tokenId) external view returns (AuditReport memory) {
        require(certificates[_tokenId].timestamp != 0, "Certificate does not exist");
        return certificates[_tokenId];
    }
}
