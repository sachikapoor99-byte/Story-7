
# Story 7 | Who Received the Infrastructure Money?

**Author:** Sachi Kapoor  
**Course:** DATA 608 – Knowledge and Visual Analytics  
**Original Assignment:** Story 1 – IIJA Funding Allocation  
**Target Audience:** Congressional Oversight Staff  
**Storytelling Framework:** Setup, Disruption, and Resolution


## Recorded Presentation

[Watch my Story 7 presentation on YouTube](https://youtu.be/JJt1PMMKnU0)


## Project Overview

For my final project, I revisited Story 1, which examined the distribution of Infrastructure Investment and Jobs Act (IIJA) funding across the United States. I redesigned my original analysis using the data visualization and storytelling principles learned throughout this course.

## Research Question

Did the March 2023 IIJA funding allocation reflect population size, and was there evidence of a funding advantage for states that voted for Joe Biden in the 2020 presidential election?

## Key Findings

- Population and total funding had a strong positive correlation of approximately 0.97.
- Alaska received approximately $5,044 per resident, compared to Florida's $369 per resident.
- The smallest population quartile received a median allocation of $1,317 per resident, compared to $514 for the largest population quartile.
- Biden-won jurisdictions received approximately $543 per resident, while Trump-won jurisdictions received approximately $616 per resident.
- The population-adjusted regression did not establish a statistically significant political funding advantage.

## Improvements from Story 1

My original submission received a grade of 90/100. Based on the feedback provided by Professor Kowalchuk, I focused on improving chart selection and saliency.

The revised presentation incorporates:

- An explicit setup, disruption, and resolution storytelling framework.
- A clearly defined target audience.
- Intentional chart selection based on the purpose of each visualization.
- Tufte's data-to-ink ratio principle.
- Selective color, direct labeling, and consistent formatting.
- Visualizations that emphasize meaningful comparisons.
- Greater attention to fidelity, simplicity, utility, amity, uniformity, and efficacy.
- A side-by-side comparison of the original and revised visualizations.

## Project Files

- `Story7_IIJA_Funding_Allocation.pdf` – Final revised presentation.
- `Story7_IIJA_Analysis_Data.csv` – Cleaned and combined dataset.
- `population.csv` – Population and election results data.
- `analyze.py` – Data preparation and statistical analysis.
- `make_deck.py` – Visualization and presentation generation.
- `requirements.txt` – Required Python libraries.

## Methodology

Python was used to clean, combine, and analyze the funding, population, and election datasets. The analysis includes correlation, per-resident funding calculations, population quartile comparisons, and descriptive regression analysis.

Funding allocations represent the March 2023 snapshot rather than actual expenditures. Differences in allocation may also reflect infrastructure needs, eligibility requirements, geographic conditions, and funding formulas. The analysis does not establish political causation.

## Data Sources

- Assignment-provided IIJA Funding as of March 2023 dataset.
- [U.S. Census Bureau – Vintage 2022 Population Estimates](https://www2.census.gov/programs-surveys/popest/tables/2020-2022/state/totals/)
- [U.S. Census Bureau – 2020 Island Areas Censuses](https://www.census.gov/newsroom/press-kits/2021/2020-island-area-census-press-kit.html)
- [Federal Election Commission – 2020 Election Results](https://www.fec.gov/resources/cms-content/documents/federalelections2020.pdf)

## Conclusion

This revised project demonstrates my growth throughout DATA 608 and highlights the importance of combining accurate data analysis with intentional visual design and effective storytelling. By applying the concepts learned throughout the semester, I transformed my original analysis into a more focused, accessible, and meaningful data story.
