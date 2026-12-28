"""GitHub social preview card (run from the repository root: python3 tools/make_social_card.py)

GitHub social preview card, 1280x640: the repo's signature result, correct versus wrong.

The two solutions are those of tools/make_cover.py (Christov 2013, tau = 1, alpha = 0.5).
Layout follows GitHub's Repo Card Template: all content inside an 80 px safe area on every side.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")   # the macOS backend measures text at 2x on Retina
import matplotlib.pyplot as plt

tau, alpha, t_show = 1.0, 0.5, 0.2          # t/t_r, the middle time of the README cover
y = np.linspace(0, 1, 401)
y_arrows = np.linspace(0, 1, 13)
BLUE, VERM, INK, GREY = 'darkblue', '#D55E00', '#111111', '#555555'


def damped_A(t, lam, c):
    b = (1 + lam*alpha)/(2*tau)
    D = (1 + lam*alpha)**2 - 4*lam*tau
    if D > 0:
        sD = np.sqrt(D)
        e1, e2 = np.exp((-b + sD/(2*tau))*t), np.exp((-b - sD/(2*tau))*t)
        return 0.5*c/sD*(e1 - e2) + 0.5*(e1 + e2)
    if D == 0:
        return np.exp(-b*t)*(c/(2*tau)*t + 1)
    sD = np.sqrt(-D)
    return np.exp(-b*t)*(c/sD*np.sin(t*sD/(2*tau)) + np.cos(t*sD/(2*tau)))


def series(t, sign, nterms):
    u = 1 - y
    for n in range(1, nterms + 1):
        lam = (n*np.pi)**2
        u = u - 2/np.pi*damped_A(t, lam, 1 + sign*lam*alpha)*np.sin(n*np.pi*y)/n
    return u


fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
fig.patch.set_facecolor('white')

COL_RIGHT = 690          # text column must end here: the axes start at 0.575*1280 = 736

def fit(x, y, text, size, weight='normal', color=INK, family=None, spacing=1.45, va='top'):
    """Draw text, shrinking it until the longest line fits the left column."""
    while True:
        t = fig.text(x/1280, y, text, fontsize=size, fontweight=weight, color=color,
                     family=family, va=va, linespacing=spacing)
        fig.canvas.draw()
        right = t.get_window_extent().x1
        if right <= COL_RIGHT or size <= 18:
            print(f'  {text.splitlines()[0][:28]:30s} {size:.0f} pt, right edge {right:.0f} px')
            return t
        t.remove()
        size -= 1

fit(84, 0.80, 'viscoelastic-startup', 42, weight='bold', family='DejaVu Sans Mono')
fit(84, 0.645, 'Exact solutions for\nstart-up flows \u2014 and the\npublished corrections\n'
    'to the wrong ones', 30)
fit(84, 0.175, 'Jupyter  \u00b7  NumPy  \u00b7  SciPy', 26, color=GREY, va='bottom')

ax = fig.add_axes([0.575, 0.145, 0.355, 0.705])
u, u_wrong = series(t_show*alpha, -1, 400), series(t_show*alpha, 1, 20000)
ax.plot(u, y, color=BLUE, linewidth=4.5, zorder=4, label='correct')
ax.quiver(0*y_arrows, y_arrows, np.interp(y_arrows, y, u), 0*y_arrows, scale=1., scale_units='xy',
          color='blue', units='inches', width=0.034, headwidth=3, headlength=4.5, headaxislength=4,
          zorder=3, clip_on=False)
ax.plot(u_wrong[1:], y[1:], color=VERM, linewidth=4.5, linestyle='dashed', zorder=4, label='wrong')
ax.set_xlim(0, 1.15)
ax.set_ylim(0, 1)
ax.set_xticks([])
ax.set_yticks([])
for side in ('top', 'right'):
    ax.spines[side].set_visible(False)
for side in ('left', 'bottom'):
    ax.spines[side].set_linewidth(2.5)
ax.legend(loc='upper right', fontsize=24, frameon=False, handlelength=1.6)
fig.savefig('assets/social-card.png', dpi=100, facecolor='white')
from PIL import Image
Image.open('assets/social-card.png').convert('RGB').save('assets/social-card.png', optimize=True)
