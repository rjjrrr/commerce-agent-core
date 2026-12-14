from commerce_agent_core import ActionProposal, DeliveryTier, PriceRequest, RiskLevel, calculate_price, sanitize_evidence


tiers = [
    DeliveryTier("standard", 1, 2_000, 1, 500, 6.0, 0.02, 0.15),
    DeliveryTier("heavy", 2_001, 10_000, 1, None, 25.0, 0.01, 0.18),
]
price = calculate_price(PriceRequest(cost=40, weight_g=500, target_profit_margin=0.20), tiers)
proposal = ActionProposal(
    action_type="price_update",
    subject_id="demo-sku-001",
    risk_level=RiskLevel.HIGH,
    payload={"suggested_price": price.final_price},
    evidence=sanitize_evidence({"api_key": "do-not-log", "reason": "target margin"}),
)
proposal.approve("reviewer@example.invalid", "approved for sandbox")
proposal.start_execution()
proposal.record_execution(True)
proposal.record_readback(True)
print({"price": price.final_price, "tier": price.final_tier, "status": proposal.status})
