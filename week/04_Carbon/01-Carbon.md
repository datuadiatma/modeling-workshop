# Increased riverine phosphate delivery
*Numerical Modeling Workshop — Fall 2026*

## The model in words

The ocean–atmosphere system is one well-mixed box holding $M_o$ moles of inorganic carbon. Carbon comes in from weathering and volcanism, and leaves as organic carbon and carbonate burial. Each flux carries a $\delta^{13}\text{C}$ value.

We track three things through time:

| Variable | Symbol | Units | What it is |
|---|---|---|---|
| Inorganic carbon in the ocean–atmosphere | $M_o$ | $10^{12}$ mol C | The reservoir size |
| Isotopic composition of carbonate | $\delta_{carb}$ | ‰ | What we measure in limestone |
| Phosphate concentration (relative to steady state) | $P$ | dimensionless | Controls organic carbon burial |

Time is in **thousands of years (ky)** and fluxes are in $10^{12}$ mol C / ky, exactly as in Fig. 1 of the paper.

## Governing equations

### Carbon mass balance

From K&A Eq. 13 (the long-term carbon balance, after assuming that carbonate burial adjusts quickly to keep alkalinity in balance):

$$
\frac{dM_o}{dt} = F_{w,org} + F_{volc} - F_{b,org} - F_{w,sil}
$$ (eq-mass)

Sources are organic carbon weathering $F_{w,org}$ and volcanic/metamorphic degassing $F_{volc}$. Sinks are organic carbon burial $F_{b,org}$ and silicate weathering $F_{w,sil}$ (which converts atmospheric CO₂ into ocean bicarbonate that is then buried as carbonate).

### Carbon isotope balance

From K&A Eq. 3, but written with every flux kept separate:

$$
\frac{d\delta_{carb}}{dt} = \frac{F_{w,carb}\,(\delta_{w,carb} - \delta_{carb}) + F_{w,org}\,(\delta_{w,org} - \delta_{carb}) + F_{volc}\,(\delta_{volc} - \delta_{carb}) - F_{b,org}\,\Delta_B}{M_o}
$$ (eq-iso)

where $\delta_{w,carb}$, $\delta_{w,org}$, and $\delta_{volc}$ are the isotopic compositions of the three carbon inputs, and $\Delta_B = \delta_{org} - \delta_{carb}$ is the offset between buried organic carbon and buried carbonate (a negative number).

```{note}
The paper (Eq. 3) lumps the three inputs into one total flux $F'_w$ with one flux-weighted composition $\delta'_w$. The two forms are identical as long as the fluxes stay constant. We keep the terms separate on purpose: in later case studies the paper changes individual fluxes (volcanism, silicate weathering, organic carbon weathering), and with the separated form **the equation never has to change**. Only the forcing does.

You can get either form from K&A Eq. 2 by expanding the product $d(M_o\delta_{carb})/dt$ with the product rule and substituting Eq. 1 for $dM_o/dt$. Try it. It is a good exercise.
```

### Atmospheric $p\text{CO}_2$

If the ocean stays saturated with respect to CaCO₃ and in equilibrium with the atmosphere, $p\text{CO}_2$ scales with the *square* of the ocean carbon reservoir (K&A Eq. 7):

$$
p\text{CO}_2(t) = p\text{CO}_2(0)\left(\frac{M_o(t)}{M_o(0)}\right)^2
$$ (eq-pco2)

Notice that $p\text{CO}_2$ does not need its own differential equation. Once we know $M_o$, we get $p\text{CO}_2$ for free *after* the loop.

### Parameterizing phosphate delivery

```{important}
**This part is not spelled out in the paper.** K&A describe the perturbation in words: *"applying a 50% increase in riverine phosphate input... the phosphate concentration increases asymptotically to 150% of its original concentration during the period of perturbation, then returns to its original concentration with a response (e-folding) time of around $10^5$ years."* They also assume that phosphate limits productivity, so organic carbon burial is proportional to phosphate. But they never write down an equation. We have to build one.
```

Here is a minimal version that matches the verbal description. Let $P$ be the ocean phosphate concentration *relative to its steady-state value* (so $P = 1$ at steady state). It relaxes toward whatever the riverine supply, $P_{in}$, is pushing it to, with an e-folding time $\tau_P = 100$ ky:

$$
\frac{dP}{dt} = \frac{P_{in}(t) - P}{\tau_P}
$$ (eq-phos)

Here $P_{in}(t) = 1$ normally, and $P_{in}(t) = 1.5$ while the 50% perturbation is on. This produces exactly the behavior the paper describes: $P$ rises asymptotically toward 1.5, then decays back to 1 with an e-folding time of $10^5$ years.

Because burial is proportional to phosphate:

$$
F_{b,org}(t) = F_{b,org}^{0}\cdot P(t)
$$ (eq-forg)

So the **perturbation lives in one place**, the forcing $P_{in}(t)$, and everything else follows from the equations above.

## Importing libraries

```python
import numpy as np
import matplotlib.pyplot as plt
```

## Setting up the parameters

All numbers come from Fig. 1 and Section 3 of the paper, except $M_o$ (discussed below) and $\tau_P$ (which the paper gives only as "around $10^5$ years").

These are the numbers that **do not change** during a run. The fluxes, which *can* change, get their own arrays later.

```python
# Isotopic compositions, in per mil (K&A Fig. 1)
d_wcarb = 0      # carbonate weathering
d_worg  = -22    # organic carbon weathering
d_volc  = -5     # volcanic / metamorphic

# Ocean-atmosphere carbon reservoir, 10^12 mol C
M_0 = 1e5 + 1.4 * 3.8e6     # atmosphere + 1.4 x ocean HCO3- (see note below)

# Other parameters
pCO2_0  = 560      # steady-state pCO2, ppm
Fborg_0 = 10000    # steady-state organic carbon burial, 10^12 mol C / ky
tau_P   = 100      # phosphate e-folding time, ky
```

```{important}
**About $M_o$.** Fig. 1 labels the oceanic HCO₃⁻ reservoir as $3.8\times10^{6}$, but $M_o$ in the equations is the *total* inorganic carbon of the ocean–atmosphere system. That is more than HCO₃⁻ alone: it also includes dissolved CO₂ and carbonate ion, and the atmosphere. We follow the implementation in the open-source notebook at [sarttiso/geochemical-models](https://github.com/sarttiso/geochemical-models) and take $M_o = M_{atm} + 1.4\,M_{HCO_3^-} \approx 5.4\times10^{6}$. The factor 1.4 is a rough scaling for the carbon that isn't bicarbonate. It is not stated in the paper, so treat it as an assumption.

If you use $3.8\times10^{6}$ directly, the model draws $p\text{CO}_2$ down to about 66 ppm instead of ~160. Exercise 3 asks you to explore this.
```

Now the starting value of $\delta_{carb}$. At steady state, the isotope balance (K&A Eq. 4) tells us what it must be. First the flux-weighted isotopic composition of everything entering the system, $\delta'_w$, then the fraction of carbon buried as organic matter, $f_{org}$:

```python
d_w   = (34000 * d_wcarb + 10000 * d_worg + 6000 * d_volc) / (34000 + 10000 + 6000)
f_org = 10000 / (34000 + 10000 + 6000)

d_carb_0 = d_w - f_org * (-29)

print(d_w, f_org, d_carb_0)
```

You should get $\delta'_w = -5.0$‰, $f_{org} = 0.2$, and $\delta_{carb,0} = 0.8$‰, exactly the steady-state values quoted in the paper.

```{note}
We did not type in $\delta_{carb,0} = 0.8$. We *computed* it from the isotope balance. That guarantees the initial condition is consistent with the equations, which is exactly what we need for a steady-state test.
```

## The governing equations as functions

This is the same idea as `dy_dt(t)` in the previous section, but now we have three coupled equations, so we write **one function per equation**. Everything an equation needs is passed in as an argument. That way, when a later case study changes volcanism or weathering, we only change the inputs, never the equations.

Each term of the equation gets its own line, so you can put your finger on a term in the equation and find the matching line of code.

```python
def dP_dt(P_in, P, tau_P):
    '''
    Eq. phos: phosphate relaxes toward its supply
    dP/dt = (P_in - P) / tau_P
    '''
    y = (P_in - P) / tau_P
    return y


def dM_dt(Fworg, Fvolc, Fborg, Fwsil):
    '''
    Eq. mass: ocean-atmosphere carbon reservoir
    dM/dt = F_w,org + F_volc - F_b,org - F_w,sil
    '''
    sources = Fworg + Fvolc     # carbon coming in
    sinks   = Fborg + Fwsil     # carbon going out
    y = sources - sinks
    return y


def dDcarb_dt(M, d_carb, Fwcarb, Fworg, Fvolc, Fborg, d_wcarb, d_worg, d_volc, deltaB):
    '''
    Eq. iso: d13C of carbonate
    '''
    # each input flux pulls d_carb toward its own isotopic value
    carb_weathering = Fwcarb * (d_wcarb - d_carb)
    org_weathering  = Fworg  * (d_worg  - d_carb)
    volcanism       = Fvolc  * (d_volc  - d_carb)

    # burial of light organic carbon pushes d_carb up (deltaB is negative)
    org_burial = - Fborg * deltaB

    y = (carb_weathering + org_weathering + volcanism + org_burial) / M
    return y
```

Two more small functions. These are not differential equations, just formulas: organic carbon burial from phosphate (Eq. {eq}`eq-forg`), and $p\text{CO}_2$ from the reservoir size (Eq. {eq}`eq-pco2`).

```python
def Fborg(P, Fborg_0):
    '''Organic carbon burial is proportional to phosphate'''
    y = Fborg_0 * P
    return y


def pCO2(M, M_0, pCO2_0):
    '''pCO2 scales with the square of the carbon reservoir'''
    y = (M / M_0)**2 * pCO2_0
    return y
```

Check the three differential equations at steady state. Every rate should be (essentially) zero:

```python
print(dP_dt(1, 1, tau_P))
print(dM_dt(10000, 6000, 10000, 6000))
print(dDcarb_dt(M_0, d_carb_0, 34000, 10000, 6000, 10000, d_wcarb, d_worg, d_volc, -29))
```

You should get three zeros (or numbers within floating-point error of zero, like `1e-17`).

## Setting up the time array

Unlike the $\cos(t)$ example, we build the whole time axis **before** the loop, because the forcing is defined at every time step.

```python
dt   = 1                        # time step, ky
time = np.arange(0, 1501, dt)   # 0, 1, 2, ..., 1500 ky
nt   = len(time)                # number of time points

print(nt)
```

You should see `1501`: 1500 steps need 1501 points (the fence posts again).

## Setting up the forcing arrays

Every flux that a case study might change gets its own array, one value per time step. `np.ones(nt)` makes an array of 1s, and multiplying by a number fills it with that number.

```python
p_in   = np.ones(nt) * 1        # phosphate supply, relative (1 = steady state)
fwcarb = np.ones(nt) * 34000    # carbonate weathering
fworg  = np.ones(nt) * 10000    # organic carbon weathering
fvolc  = np.ones(nt) * 6000     # volcanic CO2
fwsil  = np.ones(nt) * 6000     # silicate weathering
deltaB = np.ones(nt) * -29      # d_org - d_carb
```

For now, every array is flat: nothing changes through time.

## Initializing arrays to store the solution

Same as before: one array per variable, and the initial condition in slot 0. We also make arrays for burial and $p\text{CO}_2$, so we can plot them later.

```python
P      = np.ones(nt)
M      = np.ones(nt)
d_carb = np.ones(nt)
fborg  = np.ones(nt)
pco2   = np.ones(nt)

P[0]      = 1
M[0]      = M_0
d_carb[0] = d_carb_0
fborg[0]  = Fborg(P[0], Fborg_0)
pco2[0]   = pCO2(M[0], M_0, pCO2_0)
```

## Run 1: no perturbation (the sanity check)

Before we poke the system, we confirm it sits still when we leave it alone. If it drifts here, there is a bug in our equations, and a perturbation experiment would be meaningless.

Each trip through the loop does two things: (1) step the three equations forward from `i` to `i+1`, then (2) update burial and $p\text{CO}_2$ from the new values.

```python
for i in range(nt - 1):

    # (1) Forward Euler: new = old + dt * rate
    M[i+1]      = M[i]      + dt * dM_dt(fworg[i], fvolc[i], fborg[i], fwsil[i])
    d_carb[i+1] = d_carb[i] + dt * dDcarb_dt(M[i], d_carb[i], fwcarb[i], fworg[i], fvolc[i],
                                             fborg[i], d_wcarb, d_worg, d_volc, deltaB[i])
    P[i+1]      = P[i]      + dt * dP_dt(p_in[i], P[i], tau_P)

    # (2) update burial and pCO2 with the new values
    fborg[i+1] = Fborg(P[i+1], Fborg_0)
    pco2[i+1]  = pCO2(M[i+1], M_0, pCO2_0)
```

Same Forward Euler as before, just three updates instead of one. Each update reads only from index `i` (the old values) and writes to index `i+1`. Now look at how much anything moved:

```python
print('d_carb from', d_carb.min(), 'to', d_carb.max())
print('pCO2   from', pco2.min(), 'to', pco2.max())
```

Nothing changes: $\delta_{carb}$ stays at 0.8‰ and $p\text{CO}_2$ stays at 560 ppm (up to tiny round-off in the last digits). The model is at steady state. Plot it to see for yourself:

```python
plt.plot(time, d_carb, 'k-')
plt.xlabel('Time (ky)')
plt.ylabel('$\\delta_{carb}$ (‰)')
plt.title('Run 1: no perturbation')
plt.show()
```

```{admonition} Checkpoint
:class: tip
Change `d_carb[0] = d_carb_0` to `d_carb[0] = 2` and re-run Run 1. What happens to $\delta_{carb}$, and how long does it take to relax back? Your answer should be about the same number as $M_o / F'_w$ (that is, `M_0 / 50000`). Compute that number. It is the isotopic response time of the ocean.
```

## Applying the perturbation by slicing

Now the fun part. The perturbation is a 50% increase in phosphate supply from 100 ky to 600 ky (a 500 ky event; we let the system sit at steady state for the first 100 ky, as in the paper's figure). In array terms: *set a chunk of `p_in` to 1.5*.

```python
p_in[100:600] = 1.5
```

`p_in[100:600]` selects index 100 up to (but **not** including) 600, just like `range`. Because `dt = 1` ky, index number = time in ky, so this is exactly 100–600 ky. Let's look at it:

```python
plt.plot(time, p_in, 'k-')
plt.xlabel('Time (ky)')
plt.ylabel('Phosphate supply (relative)')
plt.show()
```

This is the payoff of passing everything into the functions as arguments. A different case study is just a different slicing line, for example `fvolc[100:600] = 9000`, and the equations stay untouched.

## Run 2: with the perturbation

Exactly the same loop as Run 1. We write it out again so you can see that **nothing about the method has changed**, only the forcing. The loop overwrites every slot from index 1 onward; slot 0 still holds the initial conditions.

```python
for i in range(nt - 1):

    # (1) Forward Euler: new = old + dt * rate
    M[i+1]      = M[i]      + dt * dM_dt(fworg[i], fvolc[i], fborg[i], fwsil[i])
    d_carb[i+1] = d_carb[i] + dt * dDcarb_dt(M[i], d_carb[i], fwcarb[i], fworg[i], fvolc[i],
                                             fborg[i], d_wcarb, d_worg, d_volc, deltaB[i])
    P[i+1]      = P[i]      + dt * dP_dt(p_in[i], P[i], tau_P)

    # (2) update burial and pCO2 with the new values
    fborg[i+1] = Fborg(P[i+1], Fborg_0)
    pco2[i+1]  = pCO2(M[i+1], M_0, pCO2_0)
```

The isotopic composition of organic matter is just carbonate plus the offset:

```python
d_org = d_carb + deltaB
```

Because $\Delta_B$ is constant in this case, $\delta_{org}$ is just $\delta_{carb}$ shifted by $\Delta_B$. That is why the paper says the organic curve "tracks the inorganic response, with a constant offset."

Some numbers to compare with the paper:

```python
print('Peak burial (relative):', fborg.max() / Fborg_0)
print('Final pCO2 (ppm):      ', pco2[-1])
print('Peak d_carb (per mil): ', d_carb.max())
print('Final d_carb (per mil):', d_carb[-1])
```

You should find a peak organic burial of about 1.50 times steady state, a final $p\text{CO}_2$ of about 163 ppm, a peak $\delta_{carb}$ of about 3.6‰ (shortly after the perturbation ends, around 600 ky), and a final $\delta_{carb}$ of 0.80‰. The paper quotes ~155 ppm and 3.6‰ in Section 3.1.1, so we are close but not identical. The remaining difference comes from details of their phosphate model that the paper doesn't give (see the note on phosphate above).

## Plotting: reproducing Fig. 3

Fig. 3 has two panels. The top one shows $p\text{CO}_2$ (solid, left axis) and $F_{b,org}$ relative to steady state (dashed, right axis). The bottom one shows $\delta_{carb}$ (solid, left axis) and $\delta_{org}$ (dashed, right axis). Two quantities with different units on the same panel means a **twin axis**: `ax.twinx()` makes a second y-axis that shares the same x-axis.

```python
fig, (ax1, ax3) = plt.subplots(2, 1, sharex=True, figsize=(6, 7))

# (a) pCO2 and organic carbon burial
ax1.plot(time, pco2, 'k-')
ax1.set_ylabel('Atmospheric pCO$_2$ (ppm)')
ax1.set_ylim(100, 600)
ax1.set_title('(a)')

ax2 = ax1.twinx()
ax2.plot(time, fborg / Fborg_0, 'k--')
ax2.set_ylabel('$F_{b,org}$ (relative to steady state)')
ax2.set_ylim(0.9, 1.6)

# (b) carbon isotopes
ax3.plot(time, d_carb, 'k-')
ax3.set_ylabel('$\\delta_{carb}$ (‰)')
ax3.set_ylim(-5, 5)
ax3.set_xlabel('Time (ky)')
ax3.set_title('(b)')

ax4 = ax3.twinx()
ax4.plot(time, d_org, 'k--')
ax4.set_ylabel('$\\delta_{org}$ (‰)')
ax4.set_ylim(-30, -20)

plt.tight_layout()
plt.show()
```

A quick guide to the new plotting tricks:

- `plt.subplots(2, 1, sharex=True)` stacks two panels that share one time axis.
- `ax1.twinx()` adds a right-hand y-axis (`ax2`) on the same panel as `ax1`.
- Panel (b) uses a different range on each y-axis (as in the paper), so the two curves sit apart. They have **exactly the same shape**, because $\delta_{org} = \delta_{carb} + \Delta_B$ with $\Delta_B$ fixed. Try `ax4.set_ylim(-34, -24)` and watch the dashed line land exactly on top of the solid one.

Compare your figure with Fig. 3 of the paper. You should see the same behavior:

- Organic carbon burial rises toward 1.5 and relaxes back after the perturbation.
- $p\text{CO}_2$ keeps falling *even after* the perturbation ends, because burial is still above steady state while phosphate relaxes. It levels off at roughly 160 ppm.
- $\delta_{carb}$ and $\delta_{org}$ rise in parallel, peak around 3.6‰, then return to steady state.

```{admonition} Checkpoint
:class: tip
Why does $p\text{CO}_2$ not recover to 560 ppm? Look at the model equations. Is there *anything* that pushes $M_o$ back up when it falls? (K&A discuss this shortcoming in the text and address it later with a weathering feedback.)
```

## Exercises

1. **Time step.** Change `dt` to 10 and re-run everything. Careful: the arrays are now 10 times shorter, so 100–600 ky is no longer `p_in[100:600]`. What slice do you need instead? Does the answer change much? Try `dt = 50` too.
2. **Phosphate residence time.** Change `tau_P` to 50 ky and to 200 ky. What changes about the *shape* of the $F_{b,org}$ curve? What changes about the final $p\text{CO}_2$?
3. **Reservoir size.** Set `M_0 = 3.8e6` (only the HCO₃⁻ part from Fig. 1) and re-run. What is the final $p\text{CO}_2$? Why does a *smaller* reservoir produce a *bigger* drawdown for the same excess burial flux?
4. **Steady-state shortcut.** K&A Eq. 4 says $f_{org} = (\delta'_w - \delta_{carb})/\Delta_B$. Use it to predict the *final* $\delta_{carb}$ when $F_{b,org}$ is 50% higher and total burial is unchanged, then compare with the peak in your plot. Why is the peak a little lower than the steady-state prediction?
5. **Gradual perturbation.** Instead of a sudden step, make `p_in` ramp up from 1 to 1.5 between 100 and 350 ky, then back down to 1 between 350 and 600 ky. Hint: `np.linspace(1, 1.5, 250)` makes 250 evenly spaced numbers from 1 to 1.5.
6. **Same equations, new case.** Reset `p_in` to all 1s, then apply a 50% increase in volcanic CO₂ instead: `fvolc[100:600] = 9000`. Run the loop again and plot $p\text{CO}_2$ and $\delta_{carb}$. You should not need to touch any of the functions. (This is the forcing for K&A Section 3.1.5. Our $\Delta_B$ stays fixed here, so it is not their full result. Making $\Delta_B$ respond to $p\text{CO}_2$ via K&A Eq. 10 is the next step.)