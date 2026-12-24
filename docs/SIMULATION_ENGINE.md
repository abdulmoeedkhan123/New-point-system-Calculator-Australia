# Simulation Engine

# Simulation Engine — Australian Immigration Simulator

**Document:** `docs/SIMULATION_ENGINE.md`  
**Version:** 1.0  
**Status:** Approved Baseline  
**Last Updated:** 24 December 2026

---

## 1. Purpose

The Simulation Engine models hypothetical Australian skilled migration invitation rounds.

It allows users to create applicant pools, configure invitation conditions and observe how different scenarios may affect selection outcomes.

The engine must distinguish between:

- Official historical invitation results.
- User-provided applicant information.
- Artificially generated applicants.
- Hypothetical simulation results.

The engine is an analytical tool. It does not reproduce the actual internal decision-making process of the Australian Government unless the relevant process and data are officially documented.

---

## 2. Simulation Objectives

The engine should allow users to:

1. Generate hypothetical applicant pools.
2. Configure applicant points distributions.
3. Group applicants by occupation.
4. Select a visa subclass.
5. Configure invitation capacity.
6. Apply a documented selection method.
7. Calculate simulated selection outcomes.
8. Compare different scenarios.
9. Analyse simulated invitation thresholds.
10. Compare hypothetical results with historical invitation data.

---

## 3. Simulation Architecture

The engine should contain the following components.

| Component | Responsibility |
|---|---|
| Scenario Manager | Creates and manages simulation configurations |
| Applicant Pool Generator | Creates hypothetical applicant records |
| Points Distribution Generator | Generates points distributions |
| Occupation Distribution Manager | Assigns occupations to simulated applicants |
| Selection Engine | Applies configured selection assumptions |
| Simulation Runner | Coordinates simulation execution |
| Results Processor | Calculates output metrics |
| Scenario Comparator | Compares simulation scenarios |

Each component should have a clearly defined responsibility.

The simulation engine must remain independent of the points calculator and historical data storage.

---

## 4. Simulation Input Parameters

### 4.1 Core configuration

Each simulation must accept the following parameters.

| Parameter | Type | Description |
|---|---|---|
| scenario_name | String | Name of simulation |
| visa_subclass | String | 189, 190 or 491 |
| applicant_pool_size | Integer | Number of simulated applicants |
| invitation_capacity | Integer | Number of invitations available in the scenario |
| random_seed | Integer | Reproducibility setting |
| selection_method | String | Selection methodology |
| occupation_distribution | Object | Occupation allocation assumptions |
| points_distribution | Object | Applicant points assumptions |

### 4.2 Validation

The engine must reject invalid configurations.

Examples:

- Applicant pool size is zero or negative.
- Invitation capacity is negative.
- Unsupported visa subclass.
- Invalid points distribution.
- Invalid occupation distribution.
- Unsupported selection method.

Invitation capacity greater than the applicant pool should be handled explicitly and must not produce invalid counts.

---

## 5. Hypothetical Applicant Pool Generation

### 5.1 Purpose

Generate artificial applicants for simulation.

Each generated applicant must have:

- Unique simulation identifier.
- Points score.
- Visa subclass.
- Occupation, where applicable.
- Additional simulation attributes.
- Scenario identifier.

### 5.2 Points distributions

The engine should initially support the following distribution methods:

| Method | Description |
|---|---|
| Uniform | Scores distributed across a configured range |
| Normal | Scores generated around a configured mean |
| Weighted | Scores generated according to user-defined weights |
| Custom | User-defined score frequencies |
| Historical-inspired | Distribution informed by historical data, with assumptions explicitly documented |

These distributions are mathematical modelling choices. They must not be represented as actual applicant distributions unless supported by reliable evidence.

### 5.3 Example configuration

Illustrative configuration only:

```json
{
  "scenario_name": "Example Skilled Migration Pool",
  "visa_subclass": "189",
  "applicant_pool_size": 10000,
  "invitation_capacity": 500,
  "random_seed": 42,
  "points_distribution": {
    "method": "weighted",
    "weights": {
      "65": 10,
      "70": 20,
      "75": 30,
      "80": 25,
      "85": 15
    }
  }
}
```

The example values are simulation parameters, not official migration data or forecasts.

---

## 6. Occupation Distribution

### 6.1 Purpose

Allow simulated applicants to be grouped by occupation.

### 6.2 Requirements

The engine should support:

- Single-occupation scenarios.
- Multiple-occupation scenarios.
- User-defined occupation weights.
- Occupation-based selection analysis.
- Occupation-specific output summaries.

### 6.3 Occupation validation

Where an occupation code is used, it should be checked against the application's occupation reference dataset.

The system must distinguish between:

- Known occupation.
- Unknown occupation.
- Unsupported occupation.
- Occupation with unverified migration eligibility.

Occupation membership alone must not be treated as proof of visa eligibility.

### 6.4 Future extension

Future versions may support occupation list versions, assessing authorities and pathway-specific occupation eligibility.

---

## 7. Selection Engine

### 7.1 Purpose

The Selection Engine applies the configured selection assumptions to the simulated applicant pool.

### 7.2 Initial selection method

The first implementation should support a transparent points-ranking method.

Basic process:

1. Load the simulated applicant pool.
2. Apply the selected visa subclass.
3. Validate applicant scores.
4. Sort applicants by points in descending order.
5. Apply configured invitation capacity.
6. Identify selected applicants.
7. Identify non-selected applicants.
8. Calculate the simulated selection threshold.
9. Generate a result summary.

### 7.3 Tie handling

Applicants with equal points at the selection boundary must be handled explicitly.

Possible methods:

- Select all tied applicants, allowing the simulated number of invitations to exceed capacity.
- Use a configurable tie-breaking assumption.
- Report a tie group without claiming which individuals would receive invitations.

The selected method must be visible in the scenario configuration and output.

The engine must not invent government tie-breaking rules.

### 7.4 Important limitation

A simple points-ranking simulation does not reproduce all real-world invitation processes.

Actual invitation outcomes may depend on additional factors and administrative rules not represented in the model.

---

## 8. Simulation Execution Workflow

The standard workflow is:

```text
Create Scenario
      |
      v
Validate Configuration
      |
      v
Generate Applicant Pool
      |
      v
Assign Points and Occupations
      |
      v
Apply Selection Method
      |
      v
Calculate Selection Outcomes
      |
      v
Generate Result Summary
      |
      v
Save Scenario and Results
```

### Execution requirements

- Every simulation must have a unique identifier.
- Every simulation must record its configuration.
- Random simulations must record their random seed.
- Execution failures must be recorded.
- Results must not be saved as official historical invitation data.

---

## 9. Simulation Outputs

The engine should produce a structured result.

### 9.1 Core metrics

| Metric | Description |
|---|---|
| Total applicants | Total simulated applicant pool |
| Invitation capacity | Configured invitation allocation |
| Selected applicants | Number selected by the model |
| Non-selected applicants | Number not selected |
| Simulated minimum points | Lowest selected score under the configured method |
| Highest selected points | Highest selected score |
| Average applicant points | Average points across the pool |
| Average selected points | Average points among selected applicants |

### 9.2 Additional metrics

Future versions may include:

- Selection rate.
- Points distribution by occupation.
- Applicant distribution by score.
- Score difference between selected and non-selected groups.
- Scenario-to-scenario differences.
- Sensitivity to invitation capacity.

All metrics must be calculated from the actual simulation output.

---

## 10. Reproducibility

Simulation results must be reproducible.

The engine must record:

- Random seed.
- Simulation configuration.
- Selection method.
- Algorithm version.
- Application version where available.
- Execution timestamp.

Given the same input configuration, algorithm version and random seed, the engine should produce the same result.

If the algorithm changes, the new version must be identifiable.

---

## 11. Scenario Comparison

Users should be able to compare different hypothetical scenarios.

Example comparisons:

- 5,000 applicants versus 10,000 applicants.
- 500 invitations versus 1,000 invitations.
- Different applicant points distributions.
- Different occupation distributions.
- Different visa subclasses.
- Different selection methods.

### Comparison output

The system should display:

- Configuration differences.
- Selection outcome differences.
- Changes in simulated minimum points.
- Changes in selection counts.
- Important assumptions.

Scenario comparisons must not be interpreted as evidence of actual future government invitation behaviour.

---

## 12. Historical Data Integration

Historical invitation data may be used to inform simulation assumptions.

However, the system must maintain a clear separation between historical and simulated data.

### Permitted uses

- Exploring historical points distributions where data exists.
- Comparing historical minimum invitation scores.
- Creating historical-inspired modelling assumptions.
- Testing model behaviour against published historical outcomes.

### Restrictions

- Do not treat minimum invitation scores as complete applicant distributions.
- Do not assume published invitation counts represent the entire eligible applicant pool.
- Do not fill missing historical data with invented values.
- Do not claim that historical patterns guarantee future outcomes.
- Do not mix simulated records into official historical datasets.

Every historical-inspired simulation must identify its data source and modelling assumptions.

---

## 13. Statistical Modelling and Probability

The MVP will focus on scenario modelling rather than predicting real invitation probabilities.

The following features are not part of the initial implementation:

- Guaranteed invitation probability.
- Machine-learning invitation prediction.
- Claims about actual applicant pool size without reliable data.
- Claims about unpublished government selection criteria.

Future statistical models may be introduced when sufficient representative data exists.

Any future probability model must document:

- Data source.
- Sample size.
- Missing data.
- Modelling methodology.
- Validation method.
- Model limitations.
- Performance against held-out data.

---

## 14. Simulation Data Model

The engine should use the domain entities defined in `docs/DOMAIN_MODEL.md`.

Core entities:

- SimulationScenario.
- SimulatedApplicant.
- SimulationResult.
- VisaPathway.
- Occupation.

Simulation data must include a scenario identifier so all generated applicants and results can be traced to their originating configuration.

---

## 15. Error Handling

The engine must handle:

- Invalid configuration.
- Unsupported subclass.
- Invalid applicant scores.
- Empty applicant pools.
- Invalid occupation records.
- Invalid selection capacity.
- Unsupported selection method.
- Simulation execution failure.
- Invalid distribution parameters.

Errors must be descriptive and must not silently produce misleading results.

---

## 16. Testing Requirements

### Unit tests

Test:

- Applicant pool generation.
- Points distribution generation.
- Occupation assignment.
- Selection ranking.
- Tie handling.
- Result calculations.
- Configuration validation.

### Integration tests

Test:

- Complete simulation execution.
- Scenario persistence.
- Result retrieval.
- Scenario comparison.
- Historical data integration.

### Reproducibility tests

Test that:

- Identical configuration and seed produce identical results.
- Different seeds can produce different generated pools when randomness is used.
- Changing invitation capacity changes outcomes where expected.
- Changing the points distribution changes outcomes where expected.

### Data integrity tests

Test that:

- Simulated records remain separate from historical records.
- Each simulated applicant belongs to a valid scenario.
- Selected and non-selected counts reconcile with the applicant pool.

---

## 17. Recommended Python Structure

Suggested logical package structure:

```text
src/immigration_sim/
    simulation/
        __init__.py
        models.py
        scenario_manager.py
        applicant_generator.py
        distribution_generator.py
        occupation_manager.py
        selection_engine.py
        simulation_runner.py
        results_processor.py
        scenario_comparator.py
```

Responsibilities:

| Module | Responsibility |
|---|---|
| models.py | Simulation data structures |
| scenario_manager.py | Scenario creation and validation |
| applicant_generator.py | Hypothetical applicant generation |
| distribution_generator.py | Points distribution generation |
| occupation_manager.py | Occupation allocation |
| selection_engine.py | Selection logic |
| simulation_runner.py | Execution orchestration |
| results_processor.py | Metrics and outputs |
| scenario_comparator.py | Scenario comparisons |

Inspect existing repository structure before creating or moving files.

---

## 18. AI Coding Assistant Instructions

AI coding assistants must:

1. Keep simulation logic separate from migration rules.
2. Never invent official applicant pool statistics.
3. Never present hypothetical results as historical data.
4. Record all simulation assumptions.
5. Use reproducible random seeds.
6. Validate every simulation configuration.
7. Handle ties explicitly.
8. Write automated tests.
9. Preserve historical data.
10. Document algorithm changes.
11. Avoid unsupported probability claims.
12. Maintain consistency with `docs/SCOPE.md` and `docs/DOMAIN_MODEL.md`.

---

## 19. Definition of Done

The initial Simulation Engine is complete when:

- Users can create simulation scenarios.
- Applicant pools can be generated.
- Points distributions can be configured.
- Occupations can be assigned.
- A documented selection method can be executed.
- Selected and non-selected applicants can be identified.
- Simulation results can be calculated.
- Results can be reproduced using recorded parameters.
- Historical and simulated records remain separate.
- Automated tests pass.

---

## 20. Version History

| Version | Date | Change |
|---|---|---|
| 1.0 | 24 December 2026 | Initial Simulation Engine specification |

**End of document.**