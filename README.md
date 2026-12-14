# Commerce Agent Core

Safe, deterministic building blocks for a commerce operations agent.

This repository intentionally contains **no production integrations, platform credentials, customer data, private pricing tables, deployment settings, RPA adapters, or model checkpoints**. It is the portable core extracted for learning and extension:

- deterministic cost, logistics, commission, ROI, and margin price calculation;
- explicit action-proposal lifecycle with mandatory review gates;
- recursive evidence sanitisation before logs, prompts, or UI rendering.

## Design

```text
analytics / agent suggestion
          |
          v
   ActionProposal (proposed)
          |
          +--> rejected
          |
          v
 human approval when required
          |
          v
      executing --> execution_succeeded --> readback_confirmed
```

The core never calls an e-commerce API and never executes a price, catalogue, image, or advertising mutation. Integrators must bind those actions to their own authentication, authorization, audit, and readback layers.

## Quick start

```bash
python -m pip install -e ".[test]"
python -m pytest
python examples/demo.py
```

## Pricing

Create delivery tiers from public or organization-approved commercial rules, then calculate candidates:

```python
from commerce_agent_core import DeliveryTier, PriceRequest, calculate_price

tiers = [
    DeliveryTier(
        name="standard",
        min_weight_g=1,
        max_weight_g=2_000,
        min_price=1,
        max_price=500,
        fixed_logistics_fee=6.0,
        logistics_fee_per_gram=0.02,
        commission_rate=0.15,
    )
]

result = calculate_price(
    PriceRequest(cost=40, weight_g=500, target_profit_margin=0.20),
    tiers,
)
print(result.final_price)
```

## Safety boundary

`ActionProposal` is a state machine, not an executor. Price changes, listing changes, image updates, advertisement budgets, and campaign pauses are high-risk actions by default and require review before execution.

The `sanitize_evidence` helper removes common credential fields and inline credential-like values. Treat it as a defense-in-depth guard, not a substitute for proper secret management.

## License

MIT. See [LICENSE](LICENSE).
