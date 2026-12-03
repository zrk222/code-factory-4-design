# Industry Pattern & Interaction Repository

Proven design patterns from real-world app tear-downs. Pull from these when
building specific surfaces instead of inventing generic layouts.

| App / Source | Core innovation | Agent blueprint application |
| --- | --- | --- |
| Cash App | Agentic primitives & visual receipts | Prompt-driven component assembly via Builder Lab; personalized theme engine; physical proof points (Magic Wand) |
| Boxbox Club (F1) | Widget monetization & contextual flow | 120+ home-screen widgets acting as native paywalls; contextual 1-tap track reviews transitioning into app ratings |
| Stoke (Stoic) | Reframing & instant micro-rewards | Micro-progress affirmations on onboarding; Day 1 streak rewards; reframing invite links as gifts for friends |
| One Year | Immersive OS overrides & mobile sensors | Custom hand-drawn battery/time indicators; gyroscope parallax tilt; landscape doodle clock mode |
| Nessie (Cecilia Kim) | 15-step inverted AI build pipeline | Code-first functional validation; custom Metal water shaders; single-sheet reordering modal; rolling digit displays |
| Kittl 2027 trends | Anti-AI aesthetics | Human-craft wobbly vectors; low-poly/bitmap lo-fi elements; Swiss editorial layouts |

## Growth & Retention Mechanisms (added Dec 3, Rick's email #3)

| Mechanism | Rule |
| --- | --- |
| Altruistic gifting | Reframe referral asks as gifts ("Gift a subscription to someone you care about"), never transactional invite buttons |
| Day-1 streak | Never show a 0-day streak; award a 1-day streak and badge on the user's very first action |
| Two-step review loop | Prompt an in-app item rating first; only on positive sentiment follow with the system App Store review prompt |
| Widget paywalls | Ship home-screen widget suites whose lock states act as native, high-converting paywall entry points |
| Authentic assets | Generate artwork and avatars from team or domain likeness, never generic stock AI aesthetics |

Tooling concepts from the same source (mechanism descriptions, NOT product
names - do not adopt the source's internal codenames): a deterministic
design-system assembly engine that ships routine surfaces from standard
tokens, and a real-data failure simulator that runs parallel code spikes on
real telemetry to test worst-case states (drops, declines, network loss)
before a PR is committed.

Usage: when the harness assigns a surface (paywall, onboarding, error state,
home widget), find the closest pattern above and adapt its mechanism, not its
pixels. The pillars in SKILL.md still gate the result.
