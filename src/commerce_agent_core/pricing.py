"""Deterministic price calculations with explicit logistics tiers."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable


@dataclass(frozen=True)
class DeliveryTier:
    name: str
    min_weight_g: float
    max_weight_g: float
    min_price: float
    max_price: float | None
    fixed_logistics_fee: float
    logistics_fee_per_gram: float
    commission_rate: float


@dataclass(frozen=True)
class PriceRequest:
    cost: float
    weight_g: float
    target_roi: float | None = None
    target_profit_margin: float | None = None


@dataclass(frozen=True)
class PriceCandidate:
    tier: str
    price: float
    formula: str
    eligible: bool
    rejection_reason: str | None = None


@dataclass(frozen=True)
class PriceResult:
    final_price: float
    final_tier: str
    final_formula: str
    candidates: tuple[PriceCandidate, ...]


def calculate_price(request: PriceRequest, tiers: Iterable[DeliveryTier]) -> PriceResult:
    """Return the lowest eligible price under an approved tier policy.

    Exactly one target is required: ROI is defined as `profit / cost`; profit
    margin is defined as `profit / sale_price`.
    """
    if request.cost <= 0 or request.weight_g <= 0:
        raise ValueError("cost and weight_g must be positive")
    if (request.target_roi is None) == (request.target_profit_margin is None):
        raise ValueError("provide exactly one of target_roi or target_profit_margin")
    if request.target_roi is not None and request.target_roi < 0:
        raise ValueError("target_roi must be non-negative")
    if request.target_profit_margin is not None and not 0 <= request.target_profit_margin < 1:
        raise ValueError("target_profit_margin must be in [0, 1)")

    candidates = tuple(
        _candidate(tier, request)
        for tier in tiers
        if tier.min_weight_g <= request.weight_g <= tier.max_weight_g
    )
    eligible = [candidate for candidate in candidates if candidate.eligible]
    if not eligible:
        raise ValueError("no delivery tier produced an eligible price")
    final = min(eligible, key=lambda candidate: candidate.price)
    return PriceResult(final.price, final.tier, final.formula, candidates)


def _candidate(tier: DeliveryTier, request: PriceRequest) -> PriceCandidate:
    _validate_tier(tier)
    base = request.cost + tier.fixed_logistics_fee + tier.logistics_fee_per_gram * request.weight_g
    if request.target_profit_margin is not None:
        denominator = 1 - tier.commission_rate - request.target_profit_margin
        if denominator <= 0:
            price = 0.0
        else:
            price = _money(base / denominator)
        formula = "(cost + fixed_logistics + per_gram_logistics * weight) / (1 - commission - margin)"
    else:
        assert request.target_roi is not None
        price = _money((base + request.cost * request.target_roi) / (1 - tier.commission_rate))
        formula = "(cost + fixed_logistics + per_gram_logistics * weight + cost * roi) / (1 - commission)"
    eligible = price >= tier.min_price and (tier.max_price is None or price <= tier.max_price)
    return PriceCandidate(
        tier=tier.name,
        price=price,
        formula=formula,
        eligible=eligible,
        rejection_reason=None if eligible else "calculated_price_outside_tier_range",
    )


def _validate_tier(tier: DeliveryTier) -> None:
    if tier.min_weight_g <= 0 or tier.max_weight_g < tier.min_weight_g:
        raise ValueError(f"invalid weight range for tier {tier.name}")
    if not 0 <= tier.commission_rate < 1:
        raise ValueError(f"invalid commission_rate for tier {tier.name}")
    if tier.min_price < 0 or (tier.max_price is not None and tier.max_price < tier.min_price):
        raise ValueError(f"invalid price range for tier {tier.name}")


def _money(value: float) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
