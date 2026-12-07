// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract AchievementTracker {
    address public owner;

    struct Badge {
        uint256 challengeId;
        uint256 pointsAwarded;
        string metadataUri;
        uint256 timestamp;
    }

    mapping(address => bool) public authorizedIssuers;
    mapping(address => uint256) public userPoints;
    mapping(address => mapping(uint256 => bool)) public challengeCompleted;
    mapping(address => Badge[]) private userBadges;

    event IssuerUpdated(address indexed issuer, bool allowed);
    event ChallengeCompleted(
        address indexed player,
        uint256 indexed challengeId,
        uint256 pointsAwarded,
        string metadataUri,
        uint256 timestamp
    );
    event BadgeTransferBlocked(address indexed from, address indexed to, uint256 badgeIndex);

    error NotOwner();
    error NotAuthorizedIssuer();
    error InvalidAddress();
    error ChallengeAlreadyCompleted(address player, uint256 challengeId);
    error SoulboundBadgeNonTransferable();

    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner();
        _;
    }

    modifier onlyIssuer() {
        if (msg.sender != owner && !authorizedIssuers[msg.sender]) {
            revert NotAuthorizedIssuer();
        }
        _;
    }

    constructor() {
        owner = msg.sender;
        authorizedIssuers[msg.sender] = true;
    }

    function setIssuer(address issuer, bool allowed) external onlyOwner {
        if (issuer == address(0)) revert InvalidAddress();
        authorizedIssuers[issuer] = allowed;
        emit IssuerUpdated(issuer, allowed);
    }

    function completeChallenge(
        address player,
        uint256 challengeId,
        uint256 points,
        string calldata metadataUri
    ) external onlyIssuer {
        if (player == address(0)) revert InvalidAddress();
        if (challengeCompleted[player][challengeId]) {
            revert ChallengeAlreadyCompleted(player, challengeId);
        }

        challengeCompleted[player][challengeId] = true;
        userPoints[player] += points;

        userBadges[player].push(
            Badge({
                challengeId: challengeId,
                pointsAwarded: points,
                metadataUri: metadataUri,
                timestamp: block.timestamp
            })
        );

        emit ChallengeCompleted(player, challengeId, points, metadataUri, block.timestamp);
    }

    // Soulbound / non-transferable achievement guard
    function transferBadge(address, address, uint256) external {
        emit BadgeTransferBlocked(msg.sender, address(0), 0);
        revert SoulboundBadgeNonTransferable();
    }

    function getBadgeCount(address player) external view returns (uint256) {
        return userBadges[player].length;
    }

    function getBadge(address player, uint256 index) external view returns (Badge memory) {
        return userBadges[player][index];
    }
}