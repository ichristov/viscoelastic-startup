"""Cover for the README: start-up of plane Couette flow of a Jeffreys fluid, Christov (2013), tau = 1, alpha = 0.5.

Left: the plate that was posed, H(t), and the plate the wrong solution moves, 1 - exp(-t/t_r), t_r = alpha.
Times are shown in units of t_r; the series take t in units of tau.
Right: velocity profiles at three times, correct (blue, quiver) and wrong (vermillion, dashed), the wrong one
being the textbook series, Eqs. (15)-(16), summed to 20000 terms so that it is smooth.
Run from the repository root: python3 tools/make_cover.py
"""
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# python3 tools/make_cover.py --dark  writes the dark-mode twin of the cover.
# On GitHub's dark canvas darkblue falls to about 1.4:1 contrast, so the correct curve becomes the
# sky blue of the same Okabe-Ito palette the vermillion comes from; vermillion itself clears 5.6:1.
DARK = '--dark' in sys.argv
if DARK:
    CANVAS, FG = '#0d1117', '#c9d1d9'
    CORRECT, ARROW, WRONG = '#56B4E9', '#56B4E9', '#D55E00'
    OUT = 'assets/cover-dark.png'
    plt.rcParams.update({'text.color': FG, 'axes.labelcolor': FG, 'xtick.color': FG,
                         'ytick.color': FG, 'axes.edgecolor': FG, 'axes.facecolor': CANVAS,
                         'figure.facecolor': CANVAS, 'savefig.facecolor': CANVAS})
else:
    CORRECT, ARROW, WRONG = 'darkblue', 'blue', '#D55E00'
    OUT = 'assets/cover.png'

plt.rcParams['axes.labelsize'] = 16
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12

tau = 1.0
alpha = 0.5
times = [0.02, 0.2, 2.0]   # t/t_r, that is, t/tau = 0.01, 0.1, 1 as in Fig. 1 of Christov (2013)
y = np.linspace(0, 1, 401)
y_arrows = np.linspace(0, 1, 16)


def damped_A(t, lam, c):
    """exp(-(1+lam*alpha)t/(2tau))*A_n(t) of Eqs. (16) and (43) of Christov (2013), with c = 1 +/- lam*alpha."""
    b = (1 + lam*alpha)/(2*tau)
    D = (1 + lam*alpha)**2 - 4*lam*tau
    if D > 0:
        sD = np.sqrt(D)
        e1 = np.exp((-b + sD/(2*tau))*t)
        e2 = np.exp((-b - sD/(2*tau))*t)
        return 0.5*c/sD*(e1 - e2) + 0.5*(e1 + e2)
    elif D == 0:
        return np.exp(-b*t)*(c/(2*tau)*t + 1)
    else:
        sD = np.sqrt(-D)
        return np.exp(-b*t)*(c/sD*np.sin(t*sD/(2*tau)) + np.cos(t*sD/(2*tau)))


def series(t, sign, nterms):
    """Correct series, Eqs. (42)-(43) (sign = -1), or the wrong one, Eqs. (15)-(16) (sign = +1)."""
    u = 1 - y
    for n in range(1, nterms + 1):
        lam = (n*np.pi)**2
        u = u - 2/np.pi*damped_A(t, lam, 1 + sign*lam*alpha)*np.sin(n*np.pi*y)/n
    return u


fig = plt.figure(figsize=(12, 4))
grid = fig.add_gridspec(1, 5, width_ratios=[1.6, 0.25, 1, 1, 1], wspace=0.12)

ax = fig.add_subplot(grid[0])
t = np.linspace(-0.5, 4, 400)   # t/t_r
ax.plot(t, np.where(t > 0, 1.0, 0.0), color=CORRECT, linewidth=3, label='posed start-up:\n$V_0H(t)$')
ax.plot(t, np.where(t > 0, 1 - np.exp(-t), 0.0), color=WRONG, linewidth=3, linestyle='dashed',
        label='solved ramp-up:\n' + r'$V_0(1 - \mathrm{e}^{-t/t_r})H(t)$')
ax.set_xlabel('$t/t_r$')
ax.set_ylabel(r'plate velocity, $V_\mathrm{plate}$')
ax.set_xlim(-0.5, 4)
ax.set_ylim(0, 1.15)
ax.set_yticks([0, 1])
ax.set_yticklabels(['$0$', '$V_0$'])
ax.legend(loc='lower right')

for i in range(3):
    ax = fig.add_subplot(grid[i + 2])
    u = series(times[i]*alpha, -1, 400)
    u_wrong = series(times[i]*alpha, 1, 20000)   # many terms, to smooth out the ringing near the plate
    ax.plot(u, y, color=CORRECT, linewidth=3, zorder=4, label='correct')
    ax.quiver(0*y_arrows, y_arrows, np.interp(y_arrows, y, u), 0*y_arrows, scale=1., scale_units='xy',
              color=ARROW, units='inches', width=0.031, headwidth=3, headlength=4.5, headaxislength=4,
              zorder=3, clip_on=False)
    # the wrong series is discontinuous at the moving plate, so it is drawn from the first grid point off it
    ax.plot(u_wrong[1:], y[1:], color=WRONG, linewidth=3, linestyle='dashed', zorder=4, label='wrong')
    ax.set_xlim(0, 1.15)
    ax.set_ylim(0, 1)
    ax.set_xlabel('$v_x/V_0$')
    if i == 0:
        ax.set_ylabel('$y/h_0$')
    else:
        ax.set_yticklabels([])
    ax.plot([], [], ' ', label=f'$t/t_r = {times[i]:g}$')   # time on its own legend row
    ax.legend(loc='upper right')

if DARK:
    for ax in fig.axes:
        leg = ax.get_legend()
        if leg is not None:
            leg.get_frame().set(facecolor=CANVAS, edgecolor=FG)
            for txt in leg.get_texts():
                txt.set_color(FG)
fig.savefig(OUT, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
print('wrote', OUT)
