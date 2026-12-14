import pytest

from commerce_agent_core import DeliveryTier, PriceRequest, calculate_price


TIERS = [DeliveryTier("standard", 1, 2_000, 1, 500, 6, 0.02, 0.15)]


def test_margin_price_is_deterministic() -> None:
    result = calculate_price(PriceRequest(cost=40, weight_g=500, target_profit_margin=0.20), TIERS)
    assert result.final_price == 86.15
    assert result.final_tier == "standard"


def test_exactly_one_target_is_required() -> None:
    with pytest.raises(ValueError, match="exactly one"):
        calculate_price(PriceRequest(cost=40, weight_g=500), TIERS)


def test_out_of_range_candidates_are_rejected() -> None:
    with pytest.raises(ValueError, match="no delivery tier"):
        calculate_price(PriceRequest(cost=1_000, weight_g=500, target_roi=1), TIERS)
