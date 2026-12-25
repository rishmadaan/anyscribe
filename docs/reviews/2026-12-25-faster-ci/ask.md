# The owner's ask, verbatim

## 2026-12-25, the job

> I am tired of our CI being so slow. I know we can make it at least 2x faster. Aim for 4x.
>
> Find places to break things up and parallelize. Use the T3 Code repo on Github for inspiration, they've managed to get releases across half a dozen platforms built in under 10 minutes.
>
> If we're still on stock Github Actions or something similarly slow, evaluate faster platforms like Blacksmith and Depot to help speed things up even further.
>
> Open PRs for the wins you find. Label each one "CI Win" at the top of the description, and clearly state the following near the top:
>
> 1. The immediate improvement, i.e. "2m31s -> 1m54s (x% reduction)
> 2. Estimated time and cost savings over 30 days in the codebase (30 days: 852 hours -> 205 hours (~$85 in savings)
> 3. Risk associated with merging (high, medium or low)
>
> Rank all the PRs you open in your response to me, sorted by size of win and risk (high win low risk at top). If you find enough wins, ask me for permission and I'll let you start to auto merge the low risk ones

## 2026-12-25, the review

> let's do independent reviews on all the PRs and, based on that, recommend which one should be merged, or what all should be merged and what all should be corrected.
