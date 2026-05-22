from __future__ import annotations

from pathlib import Path
from datetime import datetime

import imageio.v2 as imageio
import matplotlib
from matplotlib.patches import Ellipse
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).parent
VIDEO_PATH = ROOT / 'gaussian_fit_algorithm.mp4'
POSTER_PATH = ROOT / 'gaussian_fit_algorithm_snr30_harder_fit_poster.png'

# Video timeline configuration. The animation has four phases:
# 1) observed-data-only intro
# 2) fitting / optimizer progress
# 3) transition into full-screen 3D
# 4) final fly-around of the converged fit
DATA_ONLY_SECONDS = 8
FIT_DURATION_SECONDS = 30
TRANSITION_SECONDS = 3
FLYAROUND_SECONDS = 10
# FPS = 30
FPS = 16
DATA_ONLY_FRAMES = DATA_ONLY_SECONDS * FPS
FIT_FRAMES = FIT_DURATION_SECONDS * FPS
TRANSITION_FRAMES = TRANSITION_SECONDS * FPS
FLYAROUND_FRAMES = FLYAROUND_SECONDS * FPS
TOTAL_FRAMES = DATA_ONLY_FRAMES + FIT_FRAMES + TRANSITION_FRAMES + FLYAROUND_FRAMES
TARGET_SNR = 15.0
RENDER_ID = datetime.now().strftime('RID-%Y%m%d-%H%M%S')


def gaussian_component(x: np.ndarray, y: np.ndarray, amplitude: float, xo: float, yo: float, sigma_x: float, sigma_y: float, theta: float) -> np.ndarray:
    xo = float(xo)
    yo = float(yo)
    a = (np.cos(theta) ** 2) / (2 * sigma_x**2) + (np.sin(theta) ** 2) / (2 * sigma_y**2)
    b = -(np.sin(2 * theta)) / (4 * sigma_x**2) + (np.sin(2 * theta)) / (4 * sigma_y**2)
    c = (np.sin(theta) ** 2) / (2 * sigma_x**2) + (np.cos(theta) ** 2) / (2 * sigma_y**2)
    return amplitude * np.exp(-(a * ((x - xo) ** 2) + 2 * b * (x - xo) * (y - yo) + c * ((y - yo) ** 2)))


def gaussian_pair_2d(xy, a1, x1, y1, sx1, sy1, t1, a2, x2, y2, sx2, sy2, t2, offset):
    x, y = xy
    g1 = gaussian_component(x, y, a1, x1, y1, sx1, sy1, t1)
    g2 = gaussian_component(x, y, a2, x2, y2, sx2, sy2, t2)
    return (offset + g1 + g2).ravel()


def fit_residuals(params: np.ndarray, x: np.ndarray, y: np.ndarray, target: np.ndarray) -> np.ndarray:
    return gaussian_pair_2d((x, y), *params) - target.ravel()


def compute_noise_sigma(clean_data: np.ndarray, target_snr: float) -> float:
    signal_rms = float(np.sqrt(np.mean(clean_data**2)))
    return signal_rms / target_snr


def ease_in_out(t: float) -> float:
    return 3 * t**2 - 2 * t**3


def interpolate_params(path: list[np.ndarray], progress: float) -> tuple[np.ndarray, float]:
    if len(path) == 1:
        return path[0], 0.0
    scaled = progress * (len(path) - 1)
    idx = int(np.floor(scaled))
    idx = min(idx, len(path) - 2)
    frac = scaled - idx
    smooth_frac = ease_in_out(frac)
    current = path[idx] + (path[idx + 1] - path[idx]) * smooth_frac
    displayed_iteration = idx + smooth_frac
    return current, displayed_iteration


def style_3d_axis(ax, vmin: float, vmax: float, azim: float, title: str, iteration_text: str | None = None) -> None:
    ax.set_title(title, fontsize=14)
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.set_zlabel('pixel value')
    ax.set_zlim(vmin - 1, vmax + 1)
    ax.view_init(elev=28, azim=azim)
    if iteration_text:
        ax.text2D(
            0.02,
            0.96,
            iteration_text,
            transform=ax.transAxes,
            va='top',
            ha='left',
            fontsize=13,
            family='monospace',
            color='white',
            bbox=dict(boxstyle='round,pad=0.30', facecolor='black', alpha=0.58, edgecolor='white'),
        )


def pair_summary(params: np.ndarray) -> str:
    return (
        f'g1 A={params[0]:.2f} c=({params[1]:.1f},{params[2]:.1f}) s=({params[3]:.1f},{params[4]:.1f}) · '
        f'g2 A={params[6]:.2f} c=({params[7]:.1f},{params[8]:.1f}) s=({params[9]:.1f},{params[10]:.1f}) · '
        f'offset={params[12]:.2f}'
    )


def normalize_pair(params: np.ndarray) -> np.ndarray:
    p = params.copy()
    if p[1] > p[7]:
        p = np.array([
            p[6], p[7], p[8], p[9], p[10], p[11],
            p[0], p[1], p[2], p[3], p[4], p[5],
            p[12],
        ])
    return p


def add_gaussian_ellipses(ax, params: np.ndarray) -> None:
    colors = ['#5b2a86', '#06d6a0']
    for i, color in zip((0, 6), colors):
        ellipse = Ellipse(
            xy=(params[i + 1], params[i + 2]),
            width=2.0 * params[i + 3],
            height=2.0 * params[i + 4],
            angle=np.degrees(params[i + 5]),
            fill=False,
            edgecolor=color,
            linewidth=2.4,
            linestyle='-',
        )
        ax.add_patch(ellipse)
        ax.plot(params[i + 1], params[i + 2], marker='x', color=color, markersize=8, mew=2)


def _plot_lower_panel(
    ax_text, header, true_params_n, frame_idx, stage, current, mse
):
    ax_text.text(
        0.01,
        1.00,
        header,
        fontsize=16,
        fontweight='bold',
    )
    if type(current) == str:
        cstr = current
    else:
        cstr = f"{pair_summary(current)}"
        if mse is not None:
            cstr += f"MSE={mse:.6f}"
    ax_text.text(
        0.01,
        0.80,
        f'frame {DATA_ONLY_FRAMES + frame_idx + 1}/{TOTAL_FRAMES} · stage: {stage}',
        fontsize=14,
        family='monospace',
    )
    ax_text.text(
        0.01,
        0.60,
        f'fit params: {cstr}',
        fontsize=14,
        family='monospace',
    )
    ax_text.text(
        0.01,
        0.40,
        f'true model params: {pair_summary(true_params_n)}',
        fontsize=14,
        family='monospace',
    )
    ax_text.text(
        0.10, 0.20, RENDER_ID, fontsize=10.2, family='monospace', ha='right',
        fontweight='bold', color='#f8fafc', bbox=dict(boxstyle='round,pad=0.25',
        facecolor='#111827', alpha=0.9, edgecolor='#94a3b8')
    )


def main() -> None:
    # Fixed seed keeps the synthetic noisy dataset reproducible between runs.
    np.random.seed(7)

    # Build the x/y pixel grid used by both the synthetic data generator and fit model.
    axis = np.linspace(0, 100, 100)
    x, y = np.meshgrid(axis, axis)

    # Ground-truth parameters for the two synthetic Gaussians.
    true_params = np.array([
        11.5, 44.0, 49.0, 12.0, 7.0, 0.55,
        10.35, 55.5, 52.0, 11.0, 6.5, -0.30,
        1.6,
    ])
    # Deliberately bad but still convergent initial guess for the optimizer.
    initial_guess = np.array([
        6.0, 28.0, 30.0, 20.0, 12.0, -0.90,
        3.0, 72.0, 68.0, 18.0, 13.0, 0.95,
        3.8,
    ])

    # Create the synthetic observation by evaluating the true model, then adding noise.
    clean_data = gaussian_pair_2d((x, y), *true_params).reshape(100, 100)
    noise_sigma = compute_noise_sigma(clean_data, TARGET_SNR)
    noise = np.random.normal(0, noise_sigma, clean_data.shape)
    data_noisy = clean_data + noise

    lower_bounds = np.array([
        0.0, 0.0, 0.0, 2.0, 2.0, -np.pi / 2,
        0.0, 0.0, 0.0, 2.0, 2.0, -np.pi / 2,
        -10.0,
    ])
    upper_bounds = np.array([
        20.0, 100.0, 100.0, 30.0, 30.0, np.pi / 2,
        20.0, 100.0, 100.0, 30.0, 30.0, np.pi / 2,
        10.0,
    ])

    # Capture the optimizer path so the video can interpolate smoothly between real solver states.
    iteration_path: list[np.ndarray] = [initial_guess.copy()]

    def callback(xk: np.ndarray, *args, **kwargs) -> None:
        iteration_path.append(xk.copy())

    result = least_squares(
        fit_residuals,
        x0=initial_guess,
        bounds=(lower_bounds, upper_bounds),
        args=(x, y, data_noisy),
        method='trf',
        verbose=0,
        callback=callback,
        max_nfev=700,
    )

    fit_params = np.array(result.x)
    if np.linalg.norm(iteration_path[-1] - fit_params) > 1e-9:
        iteration_path.append(fit_params.copy())

    true_params_n = normalize_pair(true_params)
    fit_params_n = normalize_pair(fit_params)
    iteration_path = [normalize_pair(p) for p in iteration_path]

    vmin = float(min(data_noisy.min(), clean_data.min()))
    vmax = float(max(data_noisy.max(), clean_data.max()))
    final_fit = gaussian_pair_2d((x, y), *fit_params_n).reshape(100, 100)
    resid_bound = float(np.max(np.abs(data_noisy - final_fit)))

    # We collect all RGB frames, then encode once at the end into the MP4.
    frames = []
    xs = x[::4, ::4]
    ys = y[::4, ::4]
    noisy_sample = data_noisy[::4, ::4]

    # Phase 1: show only the observed 2D data before the fit starts.
    for frame_idx in range(DATA_ONLY_FRAMES):
        print("Rendering data-only frame", frame_idx + 1, "of", DATA_ONLY_FRAMES)
        fig = plt.figure(figsize=(16, 8.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 1, height_ratios=[12, 2.8])

        ax_data = fig.add_subplot(gs[0, 0])
        im = ax_data.imshow(data_noisy, origin='lower', cmap='viridis', vmin=vmin, vmax=vmax, extent=[0, 100, 0, 100])
        ax_data.set_title('Observed 2D Intensity Data', fontsize=15)
        ax_data.set_xlabel('x pixel')
        ax_data.set_ylabel('y pixel')
        cb = fig.colorbar(im, ax=ax_data, fraction=0.046, pad=0.04)
        cb.set_label('pixel value')

        ax_text = fig.add_subplot(gs[1, 0])
        ax_text.axis('off')
        # ax_text.text(0.99, 0.70, render_id, fontsize=10.2, family='monospace', ha='right', fontweight='bold', color='#f8fafc', bbox=dict(boxstyle='round,pad=0.25', facecolor='#111827', alpha=0.9, edgecolor='#94a3b8'))
        _plot_lower_panel(
            ax_text,
            (
                f"Opening data hold · two overlapping Gaussians with second amplitude "
                + f"= 90% of first · SNR={TARGET_SNR:.0f}."
            ), true_params_n, frame_idx,
            "observed data only", "not started yet", None
        )
        fig.suptitle('Two-Gaussian Fitter — Observed Data', fontsize=18, fontweight='bold')

        fig.canvas.draw()
        buffer = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8)
        frames.append(buffer.reshape(fig.canvas.get_width_height()[::-1] + (4,))[:, :, :3])
        plt.close(fig)

    # Phase 2: interpolate through the recorded optimizer states while showing the evolving fit.
    for frame_idx in range(FIT_FRAMES):
        print("Rendering fit frame", frame_idx + 1, "of", FIT_FRAMES)
        progress = frame_idx / (FIT_FRAMES - 1)
        current, displayed_iteration = interpolate_params(iteration_path, progress)
        fitted = gaussian_pair_2d((x, y), *current).reshape(100, 100)
        residuals = data_noisy - fitted
        mse = float(np.mean(residuals**2))
        show_fit_blend = ease_in_out(min(frame_idx / max(int(1.5 * FPS), 1), 1.0))

        fig = plt.figure(figsize=(16, 8.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 2, height_ratios=[12, 2.8], width_ratios=[1.9, 1.0])

        ax3d = fig.add_subplot(gs[0, 0], projection='3d')
        ax3d.plot_surface(x, y, fitted, cmap='viridis', linewidth=0, antialiased=True, alpha=0.88)
        ax3d.scatter(xs, ys, noisy_sample, c=noisy_sample, cmap='magma', s=8, alpha=0.42, depthshade=False)
        ax3d.plot(current[1:2], current[2:3], current[12:13] + current[0:1], 'wo')
        ax3d.plot(current[7:8], current[8:9], current[12:13] + current[6:7], 'wo')
        orbit_angle = 360.0 * frame_idx / FIT_FRAMES
        style_3d_axis(ax3d, vmin, vmax, orbit_angle, 'Two-Gaussian Surface During Fit', f'Iteration: {displayed_iteration:05.2f} / {len(iteration_path) - 1}')

        ax_res = fig.add_subplot(gs[0, 1])
        im_res = ax_res.imshow(residuals, origin='lower', cmap='coolwarm', vmin=-resid_bound, vmax=resid_bound, extent=[0, 100, 0, 100], alpha=show_fit_blend)
        add_gaussian_ellipses(ax_res, current)
        ax_res.set_title('Residuals (Noisy Data − Current Pair Fit)', fontsize=13)
        ax_res.set_xlabel('x pixel')
        ax_res.set_ylabel('y pixel')
        cb_res = fig.colorbar(im_res, ax=ax_res, fraction=0.046, pad=0.04)
        cb_res.set_label('error')

        ax_text = fig.add_subplot(gs[1, :])
        ax_text.axis('off')
        # ax_text.text(0.99, 0.70, render_id, fontsize=10.2, family='monospace', ha='right', fontweight='bold', color='#f8fafc', bbox=dict(boxstyle='round,pad=0.25', facecolor='#111827', alpha=0.9, edgecolor='#94a3b8'))
        stage = 'transitioning from data hold' if frame_idx < int(1.5 * FPS) else ('initial guess' if displayed_iteration < 0.5 else 'optimizer progressing' if displayed_iteration < (len(iteration_path) - 1 - 0.5) else 'converged fit')
        _plot_lower_panel(
            ax_text,
            (
                f'Real least-squares pair fit · two overlapping Gaussians · '
                f'second amplitude = 90% of first · bad initial guesses · SNR={TARGET_SNR:.0f}.'
            ),
            true_params_n, frame_idx, stage, current, mse
        )
        """
        ax_text.text(
            0.01,
            0.06,
            f'frame {DATA_ONLY_FRAMES + frame_idx + 1}/{TOTAL_FRAMES} · stage: {stage} · fit params: {pair_summary(current)} · MSE={mse:.6f}',
            fontsize=10.2,
            family='monospace',
        )
        """
        fig.suptitle('Two-Gaussian Fitter Algorithm in Action — Poor Initial Guesses, Successful Fit', fontsize=18, fontweight='bold')

        fig.canvas.draw()
        buffer = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8)
        frames.append(buffer.reshape(fig.canvas.get_width_height()[::-1] + (4,))[:, :, :3])
        plt.close(fig)

    # Phase 3 and 4: transition into, then linger on, the converged 3D solution.
    post_convergence_total_turns = 2.0
    transition_turns = 0.5
    flyaround_turns = post_convergence_total_turns - transition_turns

    for transition_idx in range(TRANSITION_FRAMES):
        print("Rendering transition frame", transition_idx + 1, "of", TRANSITION_FRAMES)
        t = transition_idx / max(TRANSITION_FRAMES - 1, 1)
        smooth_t = ease_in_out(t)
        left_ratio = 1.9 + 2.1 * smooth_t
        right_ratio = max(1.0 - 0.98 * smooth_t, 0.02)
        fig = plt.figure(figsize=(16, 8.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 2, height_ratios=[12, 2.8], width_ratios=[left_ratio, right_ratio])

        azim = 360.0 + 360.0 * transition_turns * transition_idx / max(TRANSITION_FRAMES, 1)
        ax3d = fig.add_subplot(gs[0, 0], projection='3d')
        ax3d.plot_surface(x, y, final_fit, cmap='viridis', linewidth=0, antialiased=True, alpha=0.92)
        ax3d.scatter(xs, ys, noisy_sample, c=noisy_sample, cmap='magma', s=8, alpha=0.35, depthshade=False)
        style_3d_axis(ax3d, vmin, vmax, azim, 'Converged Two-Gaussian Surface — Transition', 'Converged')

        ax_res = fig.add_subplot(gs[0, 1])
        im_res = ax_res.imshow(data_noisy - final_fit, origin='lower', cmap='coolwarm', vmin=-resid_bound, vmax=resid_bound, extent=[0, 100, 0, 100], alpha=max(1.0 - 1.15 * smooth_t, 0.0))
        ax_res.set_title('Residuals Fading Out', fontsize=13)
        ax_res.set_xlabel('x pixel')
        ax_res.set_ylabel('y pixel')
        cb_res = fig.colorbar(im_res, ax=ax_res, fraction=0.046, pad=0.04)
        cb_res.set_label('error')
        if smooth_t > 0.85:
            ax_res.axis('off')
            cb_res.remove()

        ax_text = fig.add_subplot(gs[1, :])
        ax_text.axis('off')
        # ax_text.text(0.99, 0.70, render_id, fontsize=10.2, family='monospace', ha='right', fontweight='bold', color='#f8fafc', bbox=dict(boxstyle='round,pad=0.25', facecolor='#111827', alpha=0.9, edgecolor='#94a3b8'))
        _plot_lower_panel(
            ax_text,
            (
                'Post-convergence transition — residual panel shrinks away while the '
                'two-Gaussian 3D surface takes over.'
            ),
            true_params_n, frame_idx, stage, current, None
        )
        fig.suptitle('Two-Gaussian Fitter — Transition to 3D Fly-around', fontsize=18, fontweight='bold')

        fig.canvas.draw()
        buffer = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8)
        frames.append(buffer.reshape(fig.canvas.get_width_height()[::-1] + (4,))[:, :, :3])
        plt.close(fig)

    for orbit_idx in range(FLYAROUND_FRAMES):
        print("Rendering fly-around frame", orbit_idx + 1, "of", FLYAROUND_FRAMES)
        fig = plt.figure(figsize=(16, 8.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 1, height_ratios=[12, 2.8])

        ax3d = fig.add_subplot(gs[0, 0], projection='3d')
        ax3d.plot_surface(x, y, final_fit, cmap='viridis', linewidth=0, antialiased=True, alpha=0.95)
        ax3d.scatter(xs, ys, noisy_sample, c=noisy_sample, cmap='magma', s=8, alpha=0.32, depthshade=False)
        azim = 360.0 + 360.0 * transition_turns + 360.0 * flyaround_turns * orbit_idx / max(FLYAROUND_FRAMES, 1)
        style_3d_axis(ax3d, vmin, vmax, azim, 'Converged Two-Gaussian Surface — Full Fly-around', 'Converged · fly-around')

        ax_text = fig.add_subplot(gs[1, 0])
        ax_text.axis('off')
        # ax_text.text(0.99, 0.68, render_id, fontsize=10.2, family='monospace', ha='right', fontweight='bold', color='#f8fafc', bbox=dict(boxstyle='round,pad=0.25', facecolor='#111827', alpha=0.9, edgecolor='#94a3b8'))
        _plot_lower_panel(
            ax_text,
            (
                f'10 second fly-around of the converged two-Gaussian fit · '
                f'post-convergence orbit totals two full turns · SNR={TARGET_SNR:.0f}'
            ),
            true_params_n, frame_idx, stage, current, None
        )
        fig.suptitle('Two-Gaussian Fitter — Converged 3D Fly-around', fontsize=18, fontweight='bold')

        fig.canvas.draw()
        buffer = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8)
        frame = buffer.reshape(fig.canvas.get_width_height()[::-1] + (4,))[:, :, :3]
        frames.append(frame)
        if orbit_idx == FLYAROUND_FRAMES - 1:
            fig.savefig(POSTER_PATH, dpi=150)
        plt.close(fig)

    # Encode all collected frames into the final MP4.
    imageio.mimwrite(VIDEO_PATH, frames, fps=FPS, codec='libx264', quality=8, macro_block_size=1)

    overlap_level = gaussian_component(x, y, *true_params_n[:6])[int(round(true_params_n[8])), int(round(true_params_n[7]))] / true_params_n[0]
    print(f'Wrote video: {VIDEO_PATH}')
    print(f'Wrote poster: {POSTER_PATH}')
    print(f'Target SNR: {TARGET_SNR}')
    print(f'Noise sigma: {noise_sigma:.6f}')
    print(f'Iterations captured: {len(iteration_path) - 1}')
    print(f'Total duration seconds: {TOTAL_FRAMES / FPS:.1f}')
    print(f'Approx overlap fraction at second center: {overlap_level:.3f}')
    print('Initial guess:', np.round(initial_guess, 3))
    print('True params:', np.round(true_params_n, 3))
    print('Fitted params:', np.round(fit_params_n, 3))


if __name__ == '__main__':
    main()
