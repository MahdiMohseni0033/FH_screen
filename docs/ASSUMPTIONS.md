# Assumptions

## Extracted From The Thesis

- FH is modelled as an autosomal dominant condition.
- The initial population is seeded with heterozygous FH at approximately 1 in 250.
- If one parent has heterozygous FH, each child has a 50% probability of inheriting heterozygous FH.
- If both parents have heterozygous FH, each child has a 25% probability of homozygous FH, 50% probability of heterozygous FH, and 25% probability of no FH.
- The initial population has no traceable parents or siblings.
- Individual records require family ID, birth year, birth order, personal ID, couple ID, parental couple ID, FH status, and year of death.
- Mate selection should avoid close relatives and require compatible age differences.
- Fertility is concentrated between ages 16 and 45 and uses a birth-by-maternal-age distribution.
- The childlessness assumption is 18%; the notebook/thesis fitted `N = 1.648`.
- Model stability is expected around 150-200 simulated years; the default burn-in is 200 years.
- Screening strategies include universal screening of 1-2-year-olds, FAMCAT2/EHR screening of 18-39-year-olds, and cascade testing of relatives up to third degree.
- Economic evaluation is intended over a 30-year screening period with lifetime costs and QALYs.

## Refactoring Assumptions

- Sex is added to the individual schema because the notebook did not explicitly encode it, but fertility and age-band logic require a maternal reproductive age.
- `mother_id` and `father_id` are added to make relationship tracing testable and auditable. The original tuple identifiers are still preserved.
- Children inherit the mother's `family_id`. The notebook used the first partner's family ID; because the refactored model stores sex, the mother is used consistently.
- The model uses annual pair formation among eligible living unpartnered adults rather than copying the notebook's fixed generation blocks. This preserves the thesis concepts but is not a byte-identical notebook execution.
- Spouses are traceable but excluded from blood-relative cascade testing.
- Siblings are treated as first-degree relatives for screening, matching the thesis screening logic.
- Homozygous FH mating beyond the two-heterozygous-parent case was not separately specified; any mating with at least one affected parent follows the one-affected-parent rule unless both are heterozygous.
- Economic defaults are zero placeholders. The notebook referenced widget values for age-bracket costs and QALYs, but stable values were not present as data files.

## Unresolved Items

- Original NISRA population, births, fertility, and mortality data tables are not present in the repository.
- Final widget-entered screening costs, treatment costs, and QALY values are not recoverable from the notebook alone.
- Full reproduction of the thesis figures requires source data and final calibration values.
