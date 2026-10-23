# Carbon Cycle Model
In this section we reproduce the first case study of Kump & Arthur (1999), *Interpreting carbon-isotope excursions: carbonates and organic matter* (Chem. Geol., 161, 181–198). The question the paper asks is simple: **if organic carbon burial increases by 50% for 500 thousand years, what happens to atmospheric $p\text{CO}_2$ and to the carbon isotopic composition of carbonate and organic matter?**

We will do it the same way we solved $dy/dt = \cos(t)$: write the governing equations as a function, store the solution in arrays, and step forward with Forward Euler. No `solve_ivp` yet. This time, though, we have *three* unknowns instead of one, and a *forcing* that switches on and off.

The plan:

1. Write down the governing equations.
2. Turn them into a Python function.
3. Run the model with **nothing changed** and check that it stays at steady state.
4. Apply the perturbation by **slicing an array**, run again, and plot the result to reproduce Fig. 3 of the paper.

```{note}
Open the paper next to you. We will refer to its equation numbers as (K&A Eq. 3) and so on. Fig. 1 (the steady-state carbon cycle) holds all the numbers we need.
```