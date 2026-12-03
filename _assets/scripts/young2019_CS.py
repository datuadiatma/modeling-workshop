"""
Coupled carbon-sulfur isotope box model for the Ireviken Event
(Llandovery-Wenlock boundary, early Silurian).

Reproduces Fig. 4 of:
    Young, S.A., Kleinberg, A., Owens, J.D., 2019. Geochemical evidence for
    expansion of marine euxinia during an early Silurian (Llandovery-Wenlock
    boundary) mass extinction. Earth Planet. Sci. Lett. 513, 187-196.

Starting values are from Table S3 of Young et al. (2019).
Time stepping uses simple forward Euler.

Units
    time       : Myr
    reservoirs : mol
    fluxes     : mol/Myr
    isotopes   : permil
"""

import numpy as np
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# 1. Model functions (one function per ODE)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# 2. Time
# ---------------------------------------------------------------------------

t_start = 0.0       # Myr
t_end = 3.0         # Myr
dt = 0.001          # Myr (1 kyr)

t = np.arange(t_start, t_end + dt, dt)
n = len(t)

# event window: 1 Myr, from 0.5 to 1.5 Myr (Fig. 4)
event_start = 0.5   # Myr
event_end = 1.5     # Myr
i_start = int(round(event_start / dt))
i_end = int(round(event_end / dt))


# ---------------------------------------------------------------------------
# 3. Carbon parameters (Table S3)
# ---------------------------------------------------------------------------

MC0 = 4e18          # mol, initial DIC reservoir
d13C0 = 1.0         # permil, initial seawater d13C

F_wC = 25e18 * np.ones(n)       # mol/Myr, weathering input
d13C_w = -4.6                   # permil, weathering d13C (mass balance)

F_carb = 20e18 * np.ones(n)     # mol/Myr, carbonate burial
F_org = 5e18 * np.ones(n)       # mol/Myr, organic carbon burial
D13C_org = -28.0 * np.ones(n)   # permil, d13C_org - d13C_DIC

# perturbation: organic carbon burial increased to 172%
F_org[i_start:i_end] = 5e18 * 1.72


# ---------------------------------------------------------------------------
# 4. Sulfur parameters (Table S3)
# ---------------------------------------------------------------------------

SO4_0 = 5e-3        # mol/L, initial sulfate concentration (5 mM)
V_ocean = 4.2e20    # L, effective ocean volume (see note below)
MS0 = SO4_0 * V_ocean   # mol, initial sulfate reservoir
d34S0 = 23.0        # permil, initial seawater sulfate d34S

# NOTE on V_ocean:
# The modern ocean volume is ~1.37e21 L. With that value the d34S excursion
# is only ~+3.6 permil. The sulfate-exhaustion thresholds reported in
# Young et al. (2019) (pyrite burial >401%, weathering <73%) both imply an
# initial sulfate pool of ~2.1e18 mol, which is what 4.2e20 L gives here.
# This value reproduces Fig. 4. Try V_ocean = 1.37e21 to see the difference.

F_wS = 1.5e18 * np.ones(n)      # mol/Myr, weathering input
d34S_w = 8.0                    # permil, weathering d34S (mass balance)

F_evap = 0.8e18 * np.ones(n)    # mol/Myr, evaporite + CAS burial
F_pyr = 0.7e18 * np.ones(n)     # mol/Myr, pyrite burial
D34S_pyr = -32.0 * np.ones(n)   # permil, d34S_pyr - d34S_SO4

# perturbation: pyrite burial increased to 339%,
# pyrite fractionation decreased from -32 to -20 permil
F_pyr[i_start:i_end] = 0.7e18 * 3.39
D34S_pyr[i_start:i_end] = -20.0


# ---------------------------------------------------------------------------
# 5. Empty arrays for the results
# ---------------------------------------------------------------------------

MC = np.zeros(n)
d13C = np.zeros(n)
MS = np.zeros(n)
d34S = np.zeros(n)

MC[0] = MC0
d13C[0] = d13C0
MS[0] = MS0
d34S[0] = d34S0


# ---------------------------------------------------------------------------
# 6. Forward Euler loop
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# 7. A few numbers to compare with the paper
# ---------------------------------------------------------------------------

extra_pyr = np.sum((F_pyr - 0.7e18) * dt)

print(f"Peak d13C           : {d13C.max():.2f} permil")
print(f"Peak d34S           : {d34S.max():.2f} permil")
print(f"d34S excursion      : {d34S.max() - d34S0:.2f} permil")
print(f"Minimum DIC         : {MC.min() / MC0 * 100:.0f}% of initial")
print(f"Minimum sulfate     : {MS.min() / MS0 * 100:.0f}% of initial "
      f"({MS.min() / V_ocean * 1e3:.2f} mM)")
print(f"Extra pyrite buried : {extra_pyr:.2e} mol S")


# ---------------------------------------------------------------------------
# 8. Plot
# ---------------------------------------------------------------------------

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
fig.savefig('_assets/figs/young2019_CS_model.png', dpi=300)
plt.show()