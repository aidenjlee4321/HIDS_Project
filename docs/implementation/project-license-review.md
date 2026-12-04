# Original HIDS code: license decision

December3,2026, Pacific. **Owner-approved and applied to original HIDS source.**
At observed commit a0d75e4 the canonical repository had no top-level LICENSE or
LICENSE.MIT, and no prior accepted global choice was found. The owner then answered
“Approve MIT proposal (Recommended)” to the exact original-code/copyright request.
Third-party notices do not select a license for the original HIDS contributions.
The existing installed packages and source history remain unchanged.

## Approved choice

The owner approved the standard **MIT** license for original HIDS code with exactly:

`Copyright (c) 2026 HIDS Project contributors`

Its body uses the standard MIT text already present in the bundled
nlohmann notice, with only that copyright line substituted for the original-code
license file. A complete preview is privately retained outside the checkout as
`context-search-work/attribution/proposed-project-LICENSE.txt`, SHA256
`3fb3011683209269bbff882381593a8b6d2f9ddeab6a3ccb2374645ac3a49a50`.
The approved terms are now installed at root [LICENSE](../../LICENSE), with trailing
whitespace normalized only; the word/punctuation sequence is unchanged. Active
file SHA256 is `c1f1a286923297b515749683823c44c1464943c981a9b4b533dc36367e9a5982`.
It was subsequently included byte-for-byte in the private
[.89 development installer](../validation/licensed-installer89.md), without
replacing either installed .60/.87 or publishing an artifact. The nlohmann file,
its copyright attribution and every other third-party notice remain untouched.
The active target is root `LICENSE`; README records its original-code scope
and preserves third-party terms.

MIT permits broad reuse, changes and redistribution, including commercial use,
subject to retaining the required notices. That makes reuse straightforward for
reviewers, while also permitting uses beyond this portfolio. This was an owner
rights/value choice, not a routine documentation repair. See the
[canonical MIT terms](https://opensource.org/license/mit).

GitHub distinguishes public visibility/platform view-and-fork rights from a
project's open-source license. Its [repository licensing guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)
explains the default position when no license is selected. This proposal does
not infer that previous Git push approvals settled the license choice.

Approval selects this license for original contributions only. It does not
relicense dependencies, choose browser redistribution terms, claim ownership of
third-party work, publish a new installer, promote .87 over .60 or approve a Git
commit/push. A later package build already knows how to include root LICENSE;
existing artifact bytes were not rewritten. Any later licensing/copyright change
requires a new owner decision; this step changes no third-party terms.
