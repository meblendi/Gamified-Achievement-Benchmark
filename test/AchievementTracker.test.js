const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("AchievementTracker", function () {
  it("awards points and badge, blocks duplicate challenge, and blocks badge transfer", async function () {
    const [owner, player] = await ethers.getSigners();
    const Factory = await ethers.getContractFactory("AchievementTracker");
    const contract = await Factory.deploy();
    await contract.waitForDeployment();

    await contract.completeChallenge(player.address, 101, 50, "ipfs://badge-101.json");
    expect(await contract.userPoints(player.address)).to.equal(50);
    expect(await contract.getBadgeCount(player.address)).to.equal(1);

    await expect(
      contract.completeChallenge(player.address, 101, 50, "ipfs://badge-101.json")
    ).to.be.revertedWithCustomError(contract, "ChallengeAlreadyCompleted");

    await expect(
      contract.connect(player).transferBadge(player.address, owner.address, 0)
    ).to.be.revertedWithCustomError(contract, "SoulboundBadgeNonTransferable");
  });
});