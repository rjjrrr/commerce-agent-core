import pytest

from commerce_agent_core import ActionProposal, ProposalStatus, RiskLevel


def test_high_risk_action_requires_review_and_readback() -> None:
    proposal = ActionProposal("price_update", "sku-1", RiskLevel.LOW, requires_review=False)
    assert proposal.requires_review is True
    with pytest.raises(ValueError, match="approved"):
        proposal.start_execution()
    proposal.approve("owner")
    proposal.start_execution()
    proposal.record_execution(True)
    proposal.record_readback(True)
    assert proposal.status == ProposalStatus.READBACK_CONFIRMED


def test_rejected_proposal_cannot_execute() -> None:
    proposal = ActionProposal("note", "sku-1", RiskLevel.LOW)
    proposal.reject("owner")
    with pytest.raises(ValueError):
        proposal.start_execution()
