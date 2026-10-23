"""Kump & Arthur (1999) case 3.1.1, forward Euler. Same code as the workshop page, in order."""

import numpy as np
import matplotlib.pyplot as plt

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

d_w   = (34000 * d_wcarb + 10000 * d_worg + 6000 * d_volc) / (34000 + 10000 + 6000)
f_org = 10000 / (34000 + 10000 + 6000)

d_carb_0 = d_w - f_org * (-29)

print(d_w, f_org, d_carb_0)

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

def Fborg(P, Fborg_0):
    '''Organic carbon burial is proportional to phosphate'''
    y = Fborg_0 * P
    return y


def pCO2(M, M_0, pCO2_0):
    '''pCO2 scales with the square of the carbon reservoir'''
    y = (M / M_0)**2 * pCO2_0
    return y

print(dP_dt(1, 1, tau_P))
print(dM_dt(10000, 6000, 10000, 6000))
print(dDcarb_dt(M_0, d_carb_0, 34000, 10000, 6000, 10000, d_wcarb, d_worg, d_volc, -29))

dt   = 1                        # time step, ky
time = np.arange(0, 1501, dt)   # 0, 1, 2, ..., 1500 ky
nt   = len(time)                # number of time points

print(nt)

p_in   = np.ones(nt) * 1        # phosphate supply, relative (1 = steady state)
fwcarb = np.ones(nt) * 34000    # carbonate weathering
fworg  = np.ones(nt) * 10000    # organic carbon weathering
fvolc  = np.ones(nt) * 6000     # volcanic CO2
fwsil  = np.ones(nt) * 6000     # silicate weathering
deltaB = np.ones(nt) * -29      # d_org - d_carb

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

for i in range(nt - 1):

    # (1) Forward Euler: new = old + dt * rate
    M[i+1]      = M[i]      + dt * dM_dt(fworg[i], fvolc[i], fborg[i], fwsil[i])
    d_carb[i+1] = d_carb[i] + dt * dDcarb_dt(M[i], d_carb[i], fwcarb[i], fworg[i], fvolc[i],
                                             fborg[i], d_wcarb, d_worg, d_volc, deltaB[i])
    P[i+1]      = P[i]      + dt * dP_dt(p_in[i], P[i], tau_P)

    # (2) update burial and pCO2 with the new values
    fborg[i+1] = Fborg(P[i+1], Fborg_0)
    pco2[i+1]  = pCO2(M[i+1], M_0, pCO2_0)

print('d_carb from', d_carb.min(), 'to', d_carb.max())
print('pCO2   from', pco2.min(), 'to', pco2.max())

plt.plot(time, d_carb, 'k-')
plt.xlabel('Time (ky)')
plt.ylabel('$\\delta_{carb}$ (‰)')
plt.title('Run 1: no perturbation')
plt.show()

p_in[100:600] = 1.5

plt.plot(time, p_in, 'k-')
plt.xlabel('Time (ky)')
plt.ylabel('Phosphate supply (relative)')
plt.show()

for i in range(nt - 1):

    # (1) Forward Euler: new = old + dt * rate
    M[i+1]      = M[i]      + dt * dM_dt(fworg[i], fvolc[i], fborg[i], fwsil[i])
    d_carb[i+1] = d_carb[i] + dt * dDcarb_dt(M[i], d_carb[i], fwcarb[i], fworg[i], fvolc[i],
                                             fborg[i], d_wcarb, d_worg, d_volc, deltaB[i])
    P[i+1]      = P[i]      + dt * dP_dt(p_in[i], P[i], tau_P)

    # (2) update burial and pCO2 with the new values
    fborg[i+1] = Fborg(P[i+1], Fborg_0)
    pco2[i+1]  = pCO2(M[i+1], M_0, pCO2_0)

d_org = d_carb + deltaB

print('Peak burial (relative):', fborg.max() / Fborg_0)
print('Final pCO2 (ppm):      ', pco2[-1])
print('Peak d_carb (per mil): ', d_carb.max())
print('Final d_carb (per mil):', d_carb[-1])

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
plt.savefig('fig3_reproduction.png', dpi=150)
plt.show()