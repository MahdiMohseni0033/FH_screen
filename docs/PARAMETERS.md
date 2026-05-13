# Parameters

Defaults live in `configs/default.yaml` and map directly to `fh_screener.config.ModelConfig`.

| Section | Parameter | Default | Meaning |
|---|---:|---:|---|
| population | `initial_population_per_age` | 6 | Number of progenitors created at each initial age |
| population | `initial_age_min` | 0 | Youngest initial age |
| population | `initial_age_max` | 44 | Oldest initial age, matching thesis initial cohort |
| population | `simulation_start_year` | 0 | Simulated starting year |
| population | `burn_in_years` | 200 | Stabilisation period before screening snapshot |
| population | `total_simulation_years` | 230 | Total years to simulate |
| population | `max_age` | 115 | Maximum sampled age at death |
| population | `sex_ratio_female` | 0.5 | Probability a newborn is female |
| population | `random_seed` | 42 | Seed for reproducible stochastic draws |
| fertility | `female_fertile_age_min` | 16 | Minimum female reproductive age |
| fertility | `female_fertile_age_max` | 45 | Maximum female reproductive age |
| fertility | `male_fertile_age_min` | 16 | Minimum male reproductive age |
| fertility | `male_fertile_age_max` | 70 | Maximum male reproductive age |
| fertility | `permitted_age_difference_min` | -10 | Minimum partner birth-year difference |
| fertility | `permitted_age_difference_max` | 10 | Maximum partner birth-year difference |
| fertility | `childlessness` | 0.18 | ONS childlessness assumption from thesis |
| fertility | `fertility_scale_n` | 1.648 | Thesis fitted childlessness scaling factor |
| fertility | `total_period_fertility_rate` | 1.73 | Default TPFR |
| fertility | `stabilised_total_period_fertility_rate` | 2.176 | Notebook value after year 175 |
| fertility | `stabilised_tpfr_after_year` | 175 | Simulation year at which stabilised TPFR is used |
| fertility | `birth_gaussian_amplitude` | 0.6971 | Notebook fitted birth distribution amplitude |
| fertility | `birth_gaussian_k` | 0.0116 | Notebook fitted birth distribution shape |
| fertility | `birth_gaussian_c` | 29.9187 | Notebook fitted birth distribution centre |
| mortality | `general_k` | 0.0045 | General mortality Gaussian shape |
| mortality | `general_c` | 80.0 | General mortality Gaussian centre |
| mortality | `fh_k` | 0.0005 | FH mortality Gaussian shape |
| mortality | `fh_c` | 50.0 | FH mortality Gaussian centre |
| fh | `seeding_prevalence` | 0.004 | Initial HeFH prevalence, approximately 1 in 250 |
| fh | `one_heterozygous_parent_hefh_probability` | 0.5 | Child HeFH probability if one parent has HeFH |
| fh | `two_heterozygous_parent_hofh_probability` | 0.25 | Child HoFH probability if both parents have HeFH |
| fh | `two_heterozygous_parent_hefh_probability` | 0.5 | Child HeFH probability if both parents have HeFH |
| screening | `screening_start_year` | 200 | First screening year |
| screening | `screening_duration_years` | 30 | Screening horizon |
| screening | `index_case_participation_rate` | 1.0 | Probability eligible index cases participate |
| screening | `relative_participation_rate` | 1.0 | Probability relatives participate |
| screening | `cascade_degree` | 3 | Maximum cascade relative degree |
| screening | `sensitivity` | 1.0 | Index screening sensitivity |
| screening | `specificity` | 1.0 | Index screening specificity |
| screening | `universal_child_age_min` | 1 | Universal child lower age |
| screening | `universal_child_age_max` | 2 | Universal child upper age |
| screening | `famcat2_age_min` | 18 | FAMCAT2 lower age |
| screening | `famcat2_age_max` | 39 | FAMCAT2 upper age |
| economics | `screening_test_cost` | 0.0 | Index screening cost placeholder |
| economics | `genetic_test_cost` | 0.0 | Relative genetic testing cost placeholder |
| economics | `false_positive_followup_cost` | 0.0 | Follow-up cost placeholder |
| economics | `lifetime_treatment_cost_by_age` | all 0 | Age-bracket treatment cost placeholders |
| economics | `lifetime_qaly_gain_by_age` | all 0 | Age-bracket QALY gain placeholders |
| economics | `annual_discount_rate` | 0.035 | Discount rate if future expansion applies discounting |
