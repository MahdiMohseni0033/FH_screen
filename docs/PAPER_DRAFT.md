# Draft Manuscript

## Tentative Title

An Individual-Level Microsimulation Model for Familial Hypercholesterolaemia Screening and Cascade Testing in Northern Ireland

## Abstract

Background: Familial hypercholesterolaemia (FH) is an autosomal dominant disorder associated with elevated low-density lipoprotein cholesterol and premature cardiovascular disease. Screening strategies may identify undiagnosed cases and enable cascade testing of relatives.

Methods: We developed an individual-level microsimulation model representing a Northern Ireland-like population. The model simulates population initialisation, mate selection, fertility, births, deaths, family identifiers, parent-child links, FH inheritance, and screening strategies. FH is seeded at approximately 1 in 250. Screening strategies include universal screening of young children, electronic healthcare record screening using FAMCAT2-age eligibility, and cascade testing of relatives up to third degree. Outcomes include detected FH cases, missed cases, diagnostic classifications, costs, QALYs, and cost per QALY where input values are available.

Results: [Insert reproduced detection-rate, cost, and QALY results here after running `scripts/reproduce_results.py` with confirmed input data and economic parameters.]

Conclusions: The model provides a transparent framework for evaluating FH screening and cascade testing strategies using explicit family structures and individual-level outcomes.

## Introduction

FH is a common inherited condition, with prevalence often estimated at approximately 1 in 250. Because inheritance is autosomal dominant, family-based tracing can substantially improve case finding after an index case is identified. Existing evaluations often rely on aggregate assumptions about relatives and detection yields. An individual-level microsimulation can represent family structure directly and support more detailed evaluation of screening and cascade testing.

## Methods

### Population Microsimulation

The model initialises a synthetic population aged 0-44 years. Each person receives a family identifier, birth year, birth order, personal identifier, couple identifier, parental couple identifier, FH status, death year, sex, and explicit parent identifiers. Individuals are followed over simulated years. Eligible adults are matched as couples subject to age-difference constraints and avoidance of close-relative pairings. Births are simulated using an age-specific fertility distribution and configurable total period fertility rate. Death years are sampled from separate general and FH mortality distributions.

### FH Inheritance

FH status is coded as no FH, heterozygous FH, or homozygous FH. The initial population is seeded with heterozygous FH at approximately 1 in 250. If one parent has heterozygous FH, each child has a 50% probability of heterozygous FH. If both parents have heterozygous FH, each child has a 25% probability of homozygous FH, 50% probability of heterozygous FH, and 25% probability of no FH.

### Screening Strategies

The screening framework evaluates:

- universal screening of 1-2-year-olds;
- FAMCAT2/electronic healthcare record screening of 18-39-year-olds;
- cascade testing of relatives up to a configurable degree.

For each year, eligible index cases are selected, participation is applied, screening sensitivity and specificity determine true and false positives/negatives, and relatives of true positive index cases are traced and genetically tested. Previously detected individuals are not double-counted.

### Economic Evaluation

The model calculates screening costs, genetic testing costs, false-positive follow-up costs, cumulative costs, QALYs gained, and cost per QALY. Cost and QALY values are externally configurable. In the current repository, defaults are placeholders because final economic input tables were not available as standalone data.

### Validation

Validation includes checks of seeded FH prevalence and FH prevalence among first-, second-, and third-degree relatives of FH cases. Expected approximate values are 50%, 25%, and 12.5%, subject to stochastic variation and realised family structure.

## Results

[Insert population stability results.]

[Insert FH prevalence validation table.]

[Insert universal child screening detection-rate table.]

[Insert FAMCAT2 screening detection-rate table.]

[Insert cost-effectiveness table once economic inputs are confirmed.]

## Discussion

This model provides an auditable implementation of FH population dynamics and screening. Its main strength is the explicit representation of family structure, enabling direct tracing of relatives rather than applying fixed cascade multipliers. The modular Python implementation also allows researchers to vary fertility, mortality, screening performance, participation, cascade degree, costs, and QALY assumptions.

## Strengths

- Individual-level records with parent and couple identifiers.
- Explicit FH inheritance.
- Cascade testing up to third-degree relatives.
- Reproducible command-line workflows.
- Configurable parameters and deterministic seeds.

## Limitations

- Original NISRA input tables were not present in the repository.
- Economic inputs were stored as notebook widget values and require confirmation.
- Current results should be interpreted as model-operation examples until calibrated against thesis outputs.
- The refactoring is not a byte-for-byte execution of the original notebook.

## Conclusion

The refactored microsimulation offers a transparent platform for evaluating FH screening and cascade testing strategies. With confirmed source datasets and economic inputs, it can support reproducible estimates of detection, missed cases, costs, QALYs, and ICERs.

## Possible Tables And Figures

- Table 1: Model parameters and defaults.
- Table 2: Individual record schema.
- Table 3: Screening strategy definitions.
- Table 4: Validation of FH prevalence by relative degree.
- Figure 1: Population size and live births over simulated time.
- Figure 2: Cascade detection by relative degree.
- Figure 3: Detection rates under universal child screening and FAMCAT2.
- Figure 4: Cost per QALY over the screening horizon.

## Notes And Source References

Primary source: thesis PDF in this repository, especially Chapter 4 for population/inheritance logic and Chapter 5 for screening/economic evaluation logic. Implementation source: `FH_Screener.ipynb`, excluding UI-only prototype code.
