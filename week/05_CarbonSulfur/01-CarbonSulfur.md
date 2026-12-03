# Modeling the Ireviken Event
*Numerical Modeling Workshop — Fall 2026*

## Backgound

Organic matter and pyrite are both depleted in the heavy isotope relative to the seawater they form from. Organic carbon is about 28‰ lighter than DIC (dissolved inorganic carbon), and pyrite is about 30‰ lighter than seawater sulfate. When more organic carbon and pyrite are buried, more of the light isotope is removed from the ocean, and the $\delta^{13}C$ of DIC and the $\delta^{34}S$ of sulfate both become more positive.

Burial of both organic carbon and pyrite increases when the ocean has more anoxic and sulfidic (euxinic) seafloor. This is why parallel positive $\delta^{13}C$ and $\delta^{34}S$ excursions are often interpreted as evidence for an expansion of euxinia (e.g., [Gill et al., 2011](doi:10.1038/nature09700); [Owens et al., 2013](https://www.pnas.org/doi/abs/10.1073/pnas.1305304110)).

[Young et al. (2019)](doi:10.1016/j.epsl.2019.02.023) measured $\delta^{13}C$ and $\delta^{34}S$ of carbonate-associated sulfate (CAS) in two sections, Pete Hanson Creek in Nevada and Newsom Roadcut in Tennessee. Both sections show a $\delta^{13}C$ excursion of about +4‰ and a $\delta^{34}S$ excursion of +8‰ to +18‰. They used a box model to ask how much organic carbon and pyrite burial is needed to produce these excursions.

## Model setup
The model has two reservoirs, marine DIC and marine sulfate. Each reservoir has one input (weathering) and two outputs (burial).

|Parameter                  |Carbon                           |Sulfur                              |
|---------------------------|---------------------------------|------------------------------------|
|Reservoir                  |DIC, $M_C$                       |Sulfate, $M_S$                      |
|Input.                     |Weathering, $F_{w,C}$.           |Weathering, $F_{w,S}$               |
|Output 1 (no fractionation)|Carbonate burial, $F_{carb}$     |Evaporite and CAS burial, $F_{evap}$|
|Output 2 (fractionated)    |Organic carbon burial, $F_{org}$ |Pyrite burial, $F_{pyr}$.           |

### Governing equations
#### Mass balance
The change in reservoir size is inputs minus outputs:

$$ \frac{dM_C}{dt} = F_{w,C} - F_{carb} - F_{org} $$

$$ \frac{dM_S}{dt} = F_{w,S} - F_{evap} - F_{pyr} $$

#### Isotope balance

For carbon, we track the total amount of the isotope signal, $M_C \delta_C$:

$$ \frac{d(M_C \delta_C)}{dt} = F_{w,C}\,\delta_w - F_{carb}\,\delta_C - F_{org}\,(\delta_C + \Delta_{org}) $$

Here $\Delta_{org} = \delta_{org} - \delta_C = -28‰$. Carbonate is buried with the same $\delta^{13}C$ as seawater, so it does not fractionate.

Expanding the left side with the product rule, $M_C \frac{d\delta_C}{dt} + \delta_C \frac{dM_C}{dt}$, and substituting the mass balance equation, most of the terms cancel. We are left with:

$$ \frac{d\delta_C}{dt} = \frac{F_{w,C}\,(\delta_w - \delta_C) - F_{org}\,\Delta_{org}}{M_C} $$

The sulfur equation has the same form, with pyrite in place of organic carbon:

$$ \frac{d\delta_S}{dt} = \frac{F_{w,S}\,(\delta_{w,S} - \delta_S) - F_{pyr}\,\Delta_{pyr}}{M_S} $$

These are the same equations used by [Kump and Arthur (1999)](doi:10.1016/S0009-2541(99)00086-8) for carbon. Try to derive the second equation yourself before moving on, it only takes a few lines.

Two things are worth noticing in these equations. First, $M$ is in the denominator, so a smaller reservoir responds faster to the same change in flux. Second, the fluxes in this model are fixed values. They do not depend on reservoir size, which keeps the model simple but means there are no feedbacks (recall Fig.9 and Eq. 14 in [Kump and Arthur (1999)](doi:10.1016/S0009-2541(99)00086-8)).

### Initial values

All starting values come from Table S3 of [Young et al. (2019)](doi:10.1016/j.epsl.2019.02.023), which were based on modern values ([Kurtz et al., 2003](https://doi.org/10.1029/2003PA000908)) and previous work ([Gill et al., 2011](doi:10.1038/nature09700); [Jones and Fike, 2013](https://doi.org/10.1016/j.epsl.2012.12.015)).

| Parameter                       | Carbon                | Sulfur                 |
| ------------------------------- | --------------------- | ---------------------- |
| Initial reservoir               | 4 × 10¹⁸ mol          | 5 mM                   |
| Initial δ (‰)                   | +1.0                  | +23                    |
| Weathering flux (mol/Myr)       | 25 × 10¹⁸             | 1.5 × 10¹⁸             |
| Weathering δ (‰)                | −4.6                  | +8                     |
| Unfractionated burial (mol/Myr) | 20 × 10¹⁸ (carbonate) | 0.8 × 10¹⁸ (evaporite) |
| Fractionated burial (mol/Myr)   | 5 × 10¹⁸ (organic C)  | 0.7 × 10¹⁸ (pyrite)    |
| Fractionation, Δ (‰)            | −28                   | −32                    |

You can check that the model starts at steady state. For carbon, the weathering input is 25 × (−4.6) = −115, and the burial output is 20 × 1 + 5 × (1 − 28) = −115. The two are equal, so $\delta^{13}C$ does not change before the perturbation. The sulfur side also balances (1.5 × 8 = 12, and 0.7 × (−9) + 0.8 × 23 ≈ 12.1).

## Reproduce the model in Python
Now that we know the governing equations, initial values, and other parameters, we can translate all those information into Python code.

### Importing libraries
First thing first, import the necessary Python libraries.
```python
import numpy as np
import matplotlib.pyplot as plt
```

### Setting up Time arrays
Because we model changes in reservoir and isotope composition over time (i.e., $\frac{dMC}{dt}$) we need to setup the time array. If you try to model processes that change over a distance (e.g., diagenesis) this will be length or some sort of spatial array.

```python
t_start = 0.0       # Myr
t_end = 3.0         # Myr
dt = 0.001          # Myr (1 kyr)

t = np.arange(t_start, t_end + dt, dt)
n = len(t)
```

Here, we will define the index/when we want to start and end the perturbation we will apply to the system.
```python
# event window: 1 Myr, from 0.5 to 1.5 Myr (Fig. 4)
event_start = 0.5   # Myr
event_end = 1.5     # Myr
i_start = int(round(event_start / dt))
i_end = int(round(event_end / dt))
```

### Setting up modeling parameters
The next step is creating Python variables and numpy arrays to store initial values and other variables.

In this step we also apply a perturbation by manually increasing the organic carbon and pyrite burial fluxes of the carbon and sulfur model respectively.

We use the `i_start` and `i_end` index we define in the previous step to mark when (or where in the array) we want to apply the perturbation.

```python
# Carbon Parameters
MC0 = 4e18          # mol, initial DIC reservoir
d13C0 = 1.0         # permil, initial seawater d13C

F_wC = 25e18 * np.ones(n)       # mol/Myr, weathering input
d13C_w = -4.6                   # permil, weathering d13C (mass balance)

F_carb = 20e18 * np.ones(n)     # mol/Myr, carbonate burial
F_org = 5e18 * np.ones(n)       # mol/Myr, organic carbon burial
D13C_org = -28.0 * np.ones(n)   # permil, d13C_org - d13C_DIC

# perturbation: organic carbon burial increased to 172%
F_org[i_start:i_end] = 5e18 * 1.72

# Sulfur Parameters
SO4_0 = 5e-3        # mol/L, initial sulfate concentration (5 mM)
V_ocean = 4.2e20    # L, effective ocean volume
MS0 = SO4_0 * V_ocean   # mol, initial sulfate reservoir
d34S0 = 23.0        # permil, initial seawater sulfate d34S

F_wS = 1.5e18 * np.ones(n)      # mol/Myr, weathering input
d34S_w = 8.0                    # permil, weathering d34S (mass balance)

F_evap = 0.8e18 * np.ones(n)    # mol/Myr, evaporite + CAS burial
F_pyr = 0.7e18 * np.ones(n)     # mol/Myr, pyrite burial
D34S_pyr = -32.0 * np.ones(n)   # permil, d34S_pyr - d34S_SO4

# perturbation: pyrite burial increased to 339%,
# pyrite fractionation decreased from -32 to -20 permil
F_pyr[i_start:i_end] = 0.7e18 * 3.39
D34S_pyr[i_start:i_end] = -20.0
```

### The governing equations as functions

This is the same idea as `dy_dt(t)` in the previous section, but now we have three coupled equations, so we write **one function per equation**. Everything an equation needs is passed in as an argument. That way, when a later case study changes volcanism or weathering, we only change the inputs, never the equations.

Each term of the equation gets its own line, so you can put your finger on a term in the equation and find the matching line of code.

```python
def dMC_dt(F_wC, F_carb, F_org):
    """Change in marine DIC reservoir (mol/Myr)."""
    return F_wC - F_carb - F_org


def dd13C_dt(MC, d13C, F_wC, d13C_w, F_org, D13C_org):
    """Change in seawater d13C (permil/Myr).
    Carbonate burial carries no fractionation, so it drops out.
    """
    return (F_wC * (d13C_w - d13C) - F_org * D13C_org) / MC


def dMS_dt(F_wS, F_evap, F_pyr):
    """Change in marine sulfate reservoir (mol/Myr)."""
    return F_wS - F_evap - F_pyr


def dd34S_dt(MS, d34S, F_wS, d34S_w, F_pyr, D34S_pyr):
    """Change in seawater sulfate d34S (permil/Myr).
    Evaporite (and CAS) burial carries no fractionation, so it drops out.
    """
    return (F_wS * (d34S_w - d34S) - F_pyr * D34S_pyr) / MS
```


### Initializing arrays to store the solution

We also need to create empty arrays to store model results. Just a sidenote, if we want to be pedantic, technically these are not empty arrays but rather arrays filled with zeros.

```python
MC = np.zeros(n)
d13C = np.zeros(n)
MS = np.zeros(n)
d34S = np.zeros(n)

MC[0] = MC0
d13C[0] = d13C0
MS[0] = MS0
d34S[0] = d34S0

```

### The main forward euler loop
Here is where we solve the ODEs using the forward euler method. Recall the forward euler formula:


$$ y(t + \Delta t) =y(t) +  \frac{dy(t)}{dt} \times \Delta t$$

In plain language this formula means that we can calculate numerical solutions of ODEs by stepping forward in time: start from a known state, estimate how fast it's changing, and take a small step.

Here is how you implement the forward euler method in Python
```Python
for i in range(n - 1):

    # carbon
    MC[i + 1] = MC[i] + dMC_dt(F_wC[i], F_carb[i], F_org[i]) * dt
    d13C[i + 1] = d13C[i] + dd13C_dt(MC[i], d13C[i], F_wC[i], d13C_w,
                                     F_org[i], D13C_org[i]) * dt

    # sulfur
    MS[i + 1] = MS[i] + dMS_dt(F_wS[i], F_evap[i], F_pyr[i]) * dt
    d34S[i + 1] = d34S[i] + dd34S_dt(MS[i], d34S[i], F_wS[i], d34S_w,
                                     F_pyr[i], D34S_pyr[i]) * dt

# simple check: a reservoir at or below zero means the model is no longer valid
if MC.min() <= 0:
    print("WARNING: DIC reservoir is exhausted")
if MS.min() <= 0:
    print("WARNING: sulfate reservoir is exhausted")
```

Sometimes, it is also useful to extract the model results (`max`, `min`, `average`, etc) to compare with our data or in this case the numbers presented in the Paper.

```python
extra_pyr = np.sum((F_pyr - 0.7e18) * dt)

print(f"Peak d13C           : {d13C.max():.2f} permil")
print(f"Peak d34S           : {d34S.max():.2f} permil")
print(f"d34S excursion      : {d34S.max() - d34S0:.2f} permil")
print(f"Minimum DIC         : {MC.min() / MC0 * 100:.0f}% of initial")
print(f"Minimum sulfate     : {MS.min() / MS0 * 100:.0f}% of initial "
      f"({MS.min() / V_ocean * 1e3:.2f} mM)")
print(f"Extra pyrite buried : {extra_pyr:.2e} mol S")
```

### Plotting: reproducing Fig. 4

Lastly, here is how you plot the model result using the `matplotlib` library.

```python
fig, ax = plt.subplots(3, 1, figsize=(6, 8), sharex=True)

# d13C
ax[0].plot(t, d13C, color='steelblue', lw=2)
ax[0].set_ylabel(r'$\delta^{13}$C$_{carb}$ (‰ VPDB)')

# d34S
ax[1].plot(t, d34S, color='green', lw=2, ls='--')
ax[1].set_ylabel(r'$\delta^{34}$S$_{CAS}$ (‰ VCDT)')

# reservoir size, as % of the initial reservoir so both share one axis
ax[2].plot(t, MC, color='steelblue', lw=2, label='DIC')
ax[2].set_ylabel('Carbon Reservoir(mol)')
ax[2]
ax[2].legend(frameon=False, loc='lower left')

ax[2].set_xlabel('Time (Myr)')
ax[2].set_xlim(t_start, t_end)

axt = ax[2].twinx()
axt.plot(t, MS, color='green', lw=2, ls='--', label='Sulfate')
axt.set_ylim(0, MS0*1.05)
axt.set_ylabel('Sulfate Reservoir(mol)')
axt.legend(frameon=False, loc='center left')

# shade the event in every panel
for a in ax:
    a.axvspan(event_start, event_end, color='lightgrey', zorder=0)

fig.tight_layout()
```
If you do everything correctly you should get a plot that looks like this:

```{figure} ../../_assets/figs/young2019_CS_model.png
:name: young-cs
:width: 60%
:align: center