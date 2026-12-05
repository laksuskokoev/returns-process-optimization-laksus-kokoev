# Case findings — simulated only

## Problem
Returns require manual registration, evidence checking, supervisor approval and batch refunds. We modeled changes to reduce queue and manual handling time.

## KPI comparison

| KPI | AS-IS modeled | TO-BE scenario |
|---|---:|---:|
| Mean cycle time (hours) | 60.54 | 34.51 |
| p90 cycle time (hours) | 92.69 | 66.12 |
| Completed within 48 hours (%) | 39.58 | 64.92 |

Modeled cycle time reduction: **43.0%**. Labor handling capacity: **245.93 hours** freed across 1200 simulated cases, equivalent to **221,340 RUB** at assumed 900 RUB/hour. These are NOT realized financial savings.

## Where the headline comes from

| Route | Modeled cases | Mean hours, AS-IS → TO-BE | 48-hour SLA, AS-IS → TO-BE |
|---|---:|---:|---:|
| Standard | 774 | 45.83 → 19.25 | 61.37% → 100.00% |
| Exception | 426 | 87.26 → 62.22 | 0.00% → 1.17% |

The aggregate gain hides a constraint: exception cases average more than 48 hours even in the TO-BE scenario. Focus the first pilot on eligible standard cases and keep exception routing under manual review. Separately investigate which exception stage accounts for delay before changing its rules.

## Recommendation: measure before scaling

1. **Instrument the baseline.** Log case ID, event timestamps, route, policy version, approval and refund IDs. Use one case as the analysis unit. Include all initiated cases and report how many lack a final timestamp by the analysis cutoff.
2. **Pilot eligible standard cases.** Freeze routing eligibility before rollout. Randomize eligible cases between current workflow and the new rule where practical, and compare them by assigned group. Keep exception cases on the existing route.
3. **Choose success and stop criteria in advance.** Track SLA and p90 cycle time by route, and verify duplicate refunds, wrongful approvals and complaint rates. Agree with operations and risk owners on acceptable guardrail changes and manual rollback triggers before launch.
4. **Separate capacity from money.** Validate handling minutes using recorded work time; compare any measured effect with implementation and review costs before estimating ROI.

## Limitations
TO-BE values are assumptions applied to synthetic baseline data; evidence of actual improvement does not exist. See `docs/assumptions.md`.
