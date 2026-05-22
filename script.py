from manim import *
import numpy as np

# -----------------------------
# Shared visual configuration
# -----------------------------
BG = "#1C1C1C"
PRIMARY = "#58C4DD"   # cyan
SECONDARY = "#83C167" # green
ACCENT = "#FFFF00"    # yellow
WARN = "#FF6B6B"      # red
RESID = "#FF9F1C"     # orange
MUTED = "#888888"
MONO = "Monospace"


class BaseScene(Scene):
    def setup(self):
        self.camera.background_color = BG

    def title_block(self, title: str, subtitle: str | None = None):
        t = Text(title, font=MONO, font_size=38, color=PRIMARY, weight=BOLD).to_edge(UP)
        if subtitle:
            s = Text(subtitle, font=MONO, font_size=22, color=GRAY_B).next_to(t, DOWN, buff=0.2)
            return VGroup(t, s)
        return VGroup(t)

    def pipeline_strip(self, active_idx: int):
        steps = [
            "scope", "model", "params", "seed", "mask", "fit", "outputs", "coords", "limits"
        ]
        items = []
        for i, step in enumerate(steps):
            c = ACCENT if i == active_idx else MUTED
            txt = Text(step, font=MONO, font_size=18, color=c)
            items.append(txt)
            if i < len(steps) - 1:
                items.append(Text("→", font=MONO, font_size=18, color=GRAY_D))
        bar = VGroup(*items).arrange(RIGHT, buff=0.12).to_edge(DOWN, buff=0.3)
        return bar

    def heat_panel(self, width=3.6, height=2.6, label="Observed", color=BLUE_E):
        rect = RoundedRectangle(corner_radius=0.08, width=width, height=height, fill_opacity=0.95)
        rect.set_fill(color=color, opacity=0.25)
        rect.set_stroke(color=GRAY_C, width=1.5)
        # pseudo texture points
        dots = VGroup(*[
            Dot(point=np.array([
                np.random.uniform(-width/2 + 0.1, width/2 - 0.1),
                np.random.uniform(-height/2 + 0.1, height/2 - 0.1),
                0,
            ]), radius=np.random.uniform(0.015, 0.05), color=np.random.choice([PRIMARY, SECONDARY, YELLOW, WHITE]))
            for _ in range(80)
        ])
        dots.set_opacity(0.35)
        dots.move_to(rect.get_center())
        lab = Text(label, font=MONO, font_size=18, color=GRAY_A).next_to(rect, UP, buff=0.12)
        return VGroup(rect, dots, lab)

    def gaussian_ellipse(self, w=1.5, h=0.8, angle=0.0, color=ACCENT):
        e = Ellipse(width=w, height=h, color=color, stroke_width=2.5)
        e.rotate(angle)
        return e


class Scene01_OpeningScope(BaseScene):
    def _make_astro_cutout(self):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import matplotlib.ticker as ticker

        # Two rotated 2D Gaussians + noise on an arcsec grid
        nx, ny = 320, 240
        xi = np.linspace(-15, 15, nx)
        yi = np.linspace(-12, 12, ny)
        X, Y = np.meshgrid(xi, yi)

        a1 = 0.35
        xr1 = (X + 5.5) * np.cos(a1) + (Y - 1.8) * np.sin(a1)
        yr1 = -(X + 5.5) * np.sin(a1) + (Y - 1.8) * np.cos(a1)
        G1 = 0.95 * np.exp(-(xr1**2 / (2 * 2.1**2) + yr1**2 / (2 * 1.2**2)))

        a2 = -0.5
        xr2 = (X - 5.0) * np.cos(a2) + (Y + 2.2) * np.sin(a2)
        yr2 = -(X - 5.0) * np.sin(a2) + (Y + 2.2) * np.cos(a2)
        G2 = 0.55 * np.exp(-(xr2**2 / (2 * 1.6**2) + yr2**2 / (2 * 2.4**2)))

        rng = np.random.default_rng(42)
        data = G1 + G2 + 0.032 * rng.standard_normal((ny, nx))
        data = np.clip(data, 0, None)

        fig, ax_plt = plt.subplots(figsize=(5.6, 4.0), dpi=150)
        fig.patch.set_facecolor(BG)
        ax_plt.set_facecolor(BG)

        im = ax_plt.imshow(
            data, origin='lower', extent=[-15, 15, -12, 12],
            cmap='inferno', interpolation='bilinear', aspect='auto',
        )

        for spine in ax_plt.spines.values():
            spine.set_color('#888888')
            spine.set_linewidth(1.2)
        ax_plt.tick_params(
            colors='#AAAAAA', labelsize=10,
            direction='in', length=5, width=1.0,
            top=True, right=True,
        )
        ax_plt.set_xticks([-10, -5, 0, 5, 10])
        ax_plt.set_yticks([-8, -4, 0, 4, 8])
        ax_plt.xaxis.set_major_formatter(ticker.FormatStrFormatter('%g″'))
        ax_plt.yaxis.set_major_formatter(ticker.FormatStrFormatter('%g″'))
        for lbl in ax_plt.get_xticklabels() + ax_plt.get_yticklabels():
            lbl.set_color('#AAAAAA')
        ax_plt.set_xlabel('Δα (offset)', color='#CCCCCC', fontsize=11, labelpad=5)
        ax_plt.set_ylabel('Δδ (offset)', color='#CCCCCC', fontsize=11, labelpad=5)

        cbar = fig.colorbar(im, ax=ax_plt, fraction=0.038, pad=0.025)
        cbar.ax.tick_params(colors='#AAAAAA', labelsize=9, direction='in')
        cbar.outline.set_edgecolor('#666666')
        cbar.set_label('intensity (arb.)', color='#AAAAAA', fontsize=9, labelpad=4)

        fig.tight_layout()
        out_path = '/tmp/manim_astro_cutout.png'
        fig.savefig(out_path, dpi=150, facecolor=BG, bbox_inches='tight')
        # fig.savefig(out_path, dpi=150, facecolor=BG)
        plt.close(fig)

        # return ImageMobject(out_path).set_width(5.8)
        return ImageMobject(out_path).set_width(6.0)

    def construct(self):
        import time
        header = self.title_block(
            "Astroviper Multi-Gaussian 2D Fitting",
            "Generic image-plane fitting for astronomical data",
        )
        author = VGroup(
            Text("Dave Mehringer", font=MONO, font_size=20, color="#39FF14"),
            Text(time.strftime("%Y%m%d-%H%M%S"), font=MONO, font_size=16, color="#39FF14"),
        ).arrange(DOWN).next_to(header, DOWN, buff=0.2)
        pipe = self.pipeline_strip(active_idx=0)
        panel = self._make_astro_cutout().shift(DOWN * 0.70)
        """
        panel_label = Text(
            "Astronomical cutout", font=MONO, font_size=18, color=GRAY_A
        ).next_to(panel, UP, buff=0.1)
        """
        tags = VGroup(
            Text("compact emission", font=MONO, font_size=18, color=GRAY_A),
            Text("blended structure", font=MONO, font_size=18, color=GRAY_A),
            Text("image-plane fit", font=MONO, font_size=18, color=GRAY_A),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16).to_corner(UR).shift(DOWN * 1.5)
        """
        import time
        author = VGroup(
            Text("Dave Mehringer", font=MONO, font_size=14, color=GRAY_B),
            Text(time.strftime("%Y%m%d-%H%M%S"), font=MONO, font_size=14, color=GRAY_B),
        ).arrange(DOWN, aligned_edge=RIGHT, buff=0.1).to_corner(DR).shift(UP * 0.0)
        """

        self.play(FadeIn(header, shift=UP * 0.2), run_time=1.2)
        self.play(FadeIn(author), run_time=0.8)
        # self.play(FadeIn(panel, scale=0.97), FadeIn(panel_label), run_time=1.2)
        self.play(FadeIn(panel, scale=1.2), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 0.2) for t in tags], lag_ratio=0.15), run_time=1.0)
        self.play(FadeIn(pipe), run_time=0.6)
        self.wait(3.0)


class Scene02_ModelDefinition(BaseScene):
    def _make_model_panels(self):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        nx, ny = 160, 120
        xi = np.linspace(-4, 4, nx)
        yi = np.linspace(-3, 3, ny)
        X, Y = np.meshgrid(xi, yi)

        offset_val = 0.08

        a1 = 0.4
        xr1 =  X * np.cos(a1) + Y * np.sin(a1)
        yr1 = -X * np.sin(a1) + Y * np.cos(a1)
        G1 = 0.90 * np.exp(-(xr1**2 / (2 * 1.1**2) + yr1**2 / (2 * 0.5**2)))

        a2 = -0.6
        xr2 =  X * np.cos(a2) + Y * np.sin(a2)
        yr2 = -X * np.sin(a2) + Y * np.cos(a2)
        G2 = 0.55 * np.exp(-(xr2**2 / (2 * 0.8**2) + yr2**2 / (2 * 1.5**2)))

        model = offset_val + G1 + G2
        vmax = model.max()

        panels = [
            ('offset', np.full((ny, nx), offset_val)),
            ('G1',     G1),
            ('G2',     G2),
            ('model',  model),
        ]
        paths = {}
        for name, data in panels:
            fig, ax = plt.subplots(figsize=(2.5, 1.9), dpi=150)
            fig.patch.set_facecolor(BG)
            ax.set_facecolor(BG)
            ax.imshow(data, origin='lower', cmap='inferno',
                      vmin=0, vmax=vmax,
                      interpolation='bilinear', aspect='auto')
            ax.axis('off')
            out = f'/tmp/manim_panel_{name}.png'
            fig.savefig(out, dpi=150, facecolor=BG,
                        bbox_inches='tight', pad_inches=0.02)
            plt.close(fig)
            paths[name] = out
        return paths

    def construct(self):
        header = self.title_block("Model definition")
        pipe = self.pipeline_strip(active_idx=1)

        # G(x,y) definition shown first — rotated elliptical form
        g_def = MathTex(
            r"G(x,y)=A\exp\!\left(-\frac{u^2}{2\sigma_x^2}-\frac{v^2}{2\sigma_y^2}\right)",
            color=PRIMARY,
            font_size=34,
        ).next_to(header, DOWN, buff=0.40)

        rot_note = MathTex(
            r"u=(x-x_0)\cos\theta+(y-y_0)\sin\theta,\quad "
            r"v=-(x-x_0)\sin\theta+(y-y_0)\cos\theta",
            color=PRIMARY,
            font_size=34,
        ).next_to(g_def, DOWN, buff=0.25)

        # Full model equation below
        eq = MathTex(
            r"\mathrm{model}(x,y)=\mathrm{offset}+\sum_i G_i(x,y)",
            color=WHITE,
            font_size=36,
        ).next_to(rot_note, DOWN, buff=0.35)

        # Generate panel images on a shared intensity scale
        paths = self._make_model_panels()
        pw, ph = 2.5, 1.9

        img_off = ImageMobject(paths['offset']).stretch_to_fit_width(pw).stretch_to_fit_height(ph)
        img_g1  = ImageMobject(paths['G1']).stretch_to_fit_width(pw).stretch_to_fit_height(ph)
        img_g2  = ImageMobject(paths['G2']).stretch_to_fit_width(pw).stretch_to_fit_height(ph)
        img_mod = ImageMobject(paths['model']).stretch_to_fit_width(pw).stretch_to_fit_height(ph)

        op_p1 = MathTex(r"+", color=GRAY_A, font_size=38)
        op_p2 = MathTex(r"+", color=GRAY_A, font_size=38)
        op_eq = MathTex(r"=", color=GRAY_A, font_size=38)

        row = Group(img_off, op_p1, img_g1, op_p2, img_g2, op_eq, img_mod)
        row.arrange(RIGHT, buff=0.22).next_to(eq, DOWN, buff=0.75)

        # Labels above each panel (positioned after row is placed)
        lbl_off = Text("offset",       font=MONO, font_size=16, color=GRAY_A ).next_to(img_off, UP, buff=0.08)
        lbl_g1  = Text("component 1",  font=MONO, font_size=16, color=PRIMARY ).next_to(img_g1,  UP, buff=0.08)
        lbl_g2  = Text("component 2",  font=MONO, font_size=16, color=SECONDARY).next_to(img_g2, UP, buff=0.08)
        lbl_mod = Text("sum (model)",  font=MONO, font_size=16, color=ACCENT  ).next_to(img_mod, UP, buff=0.08)

        # Thin colored borders
        bdr_off = SurroundingRectangle(img_off, color=GRAY_C,   stroke_width=1.2, buff=0)
        bdr_g1  = SurroundingRectangle(img_g1,  color=PRIMARY,  stroke_width=1.2, buff=0)
        bdr_g2  = SurroundingRectangle(img_g2,  color=SECONDARY,stroke_width=1.2, buff=0)
        bdr_mod = SurroundingRectangle(img_mod, color=ACCENT,   stroke_width=1.8, buff=0)

        self.play(FadeIn(header), run_time=0.8)
        self.play(Write(g_def), run_time=1.3)
        self.play(Write(rot_note), run_time=0.9)
        self.play(Write(eq), run_time=1.0)
        self.play(
            FadeIn(img_off), FadeIn(lbl_off), FadeIn(bdr_off),
            run_time=0.7,
        )
        self.play(
            FadeIn(op_p1), FadeIn(img_g1), FadeIn(lbl_g1), FadeIn(bdr_g1),
            run_time=0.7,
        )
        self.play(
            FadeIn(op_p2), FadeIn(img_g2), FadeIn(lbl_g2), FadeIn(bdr_g2),
            run_time=0.7,
        )
        self.play(
            FadeIn(op_eq), FadeIn(img_mod), FadeIn(lbl_mod), FadeIn(bdr_mod),
            run_time=0.9,
        )
        self.play(FadeIn(pipe), run_time=0.5)
        self.wait(4.3)


class Scene03_ParameterizationAndInternalState(BaseScene):
    def _make_gaussian_3d_panel(self):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        sx, sy, theta, amp = 1.5, 0.7, 0.5, 1.0
        nx = 80
        xi = np.linspace(-3.5, 3.5, nx)
        X, Y = np.meshgrid(xi, xi)
        ct, st = np.cos(theta), np.sin(theta)
        Xr =  X * ct + Y * st
        Yr = -X * st + Y * ct
        Z = amp * np.exp(-(Xr**2 / (2 * sx**2) + Yr**2 / (2 * sy**2)))

        # fig = plt.figure(figsize=(12.0, 5.4), facecolor=BG)
        fig = plt.figure(figsize=(15.0, 15), facecolor=None)
        # ax = fig.add_axes([0.0, 0.05, 0.52, 0.92], projection='3d')
        ax = fig.add_axes([0.0, 0.05, 0.52, 0.92], projection='3d')
        # ax.set_facecolor(BG)
        ax.set_facecolor((0, 0, 0, 0))   # transparent axes background
        fig.patch.set_alpha(0.0)         # transparent figure background

        lim = 3.5
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_zlim(0, amp * 1.3)

        # z=0 base plane
        pxi = np.linspace(-lim, lim, 2)
        PX, PY = np.meshgrid(pxi, pxi)
        # Gaussian surface
        ax.plot_surface(X, Y, Z, cmap='viridis', alpha=0.50,
                        linewidth=0, antialiased=True, rcount=60, ccount=60)

        """
        ax.plot_surface(
            PX, PY, np.zeros_like(PX),
            color='#3C3C3C', alpha=0.92, linewidth=0
        )
        """
        """
        ax.plot_surface(
            PX, PY, np.zeros_like(PX),
            color='black', alpha=0, linewidth=0, shade=False
        )
        """

        # Amplitude: vertical line floor → peak
        ax.plot([0, 0], [0, 0], [0, amp],
                color='white', linewidth=2.0, linestyle='--', alpha=0.95)
        ax.text(0.2, -0.25, amp * 1.08, r'$A$',
                color='white', fontsize=30, fontweight='bold')

        # σ_a: major axis at z=0
        ax.plot([-sx*ct, sx*ct], [-sx*st, sx*st], [0, 0],
                color='#58C4DD', linewidth=2.5)
        ax.text(sx*ct*1.4, sx*st*1.4, 0.02,
                r'$\sigma_a$', color='#58C4DD', fontsize=30)

        # σ_b: minor axis at z=0
        ax.plot([sy*st, -sy*st], [-sy*ct, sy*ct], [0, 0],
                color='white', linewidth=2.0)
        ax.text(-sy*st*1.4, sy*ct*1.4, 0.02,
                r'$\sigma_b$', color='#83C167', fontsize=30)

        # θ arc
        r = 0.80
        arc_t = np.linspace(0, theta, 40)
        ax.plot(r*np.cos(arc_t), r*np.sin(arc_t), np.zeros(40),
                color='#FFFF00', linewidth=2.0, alpha=0.95)
        mid = theta / 2
        z0 = 0.2
        ax.text(r*np.cos(mid)*1.6, r*np.sin(mid)*1.6, 0.02,
                r'$\theta$', color='#FFFF00', fontsize=30)
        ax.plot([0, r*1.2], [0, 0], [z0, z0],
                color='white', linewidth=10, linestyle=':', alpha=0.7)


        z_grid = -0.01
        grid_vals = np.linspace(-lim, lim, 9)

        for x in grid_vals:
            ax.plot([x, x], [-lim, lim], [z_grid, z_grid],
                color='#666666', linewidth=0.8, alpha=0.7)

        for y in grid_vals:
            ax.plot([-lim, lim], [y, y], [z_grid, z_grid],
                color='#666666', linewidth=0.8, alpha=0.7)


        ax.set_axis_off()
        ax.view_init(elev=40, azim=-55)
        ax.set_box_aspect([1, 1, 0.9])

        out = '/tmp/manim_g0_3d_v6.png'
        # fig.savefig(out, dpi=150, facecolor=BG)  # NO bbox_inches='tight'
        fig.savefig(out, dpi=150, transparent=True)
        plt.close(fig)
        return out

    def construct(self):
        header = self.title_block("Internal parameterization")
        pipe = self.pipeline_strip(active_idx=2)

        # Two-line parameter vector: ( on line 1 only, ) on line 2 only.
        # Measure the prefix width at render time so A_1 lands under A_0.
        line1 = MathTex(
            r"\bigl(\,\mathrm{offset},\;A_0,\;x_0,\;y_0,\;\sigma_{a,0},\;\sigma_{b,0},\;\theta_0,",
            color=WHITE, font_size=44,
        )
        line2 = MathTex(
            r"A_1,\;x_1,\;y_1,\;\sigma_{a,1},\;\sigma_{b,1},\;\theta_1\,\bigr)",
            color=WHITE, font_size=44,
        )
        _prefix = MathTex(r"\bigl(\,\mathrm{offset},\;\ \ \ \ \ \ ", font_size=44)
        indent = _prefix.width

        vec = VGroup(line1, line2).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        vec.next_to(header, DOWN, buff=0.45)
        line2.shift(RIGHT * indent)

        # 3D Gaussian panel
        g0_path = self._make_gaussian_3d_panel()
        img_g0 = ImageMobject(g0_path).set_width(11.5)
        # img_g0 = ImageMobject(g0_path).width = 15
        # img_g0 = ImageMobject(g0_path).height = 30
        # img_g0.next_to(vec, DOWN, buff=0.3)
        # img_g0.next_to(vec, DOWN, buff=4)
        img_g0.next_to(vec, RIGHT, buff=-6)
        img_g0.shift(UP * -2.5)
        img_g0.move_to([img_g0.get_center()[0], img_g0.get_center()[1], 0])

        self.play(FadeIn(header), run_time=0.8)
        self.play(Write(line1), run_time=1.2)
        self.play(Write(line2), run_time=1.2)
        self.play(FadeIn(img_g0), run_time=0.9)
        self.play(FadeIn(pipe), run_time=0.6)
        self.wait(9.2)


class Scene04_InputConventionsFwhmSigma(BaseScene):
    def construct(self):
        header = self.title_block("Input conventions: FWHM → sigma")

        left_box = RoundedRectangle(width=6, height=2.2, corner_radius=0.08, color=GRAY_B)
        right_box = RoundedRectangle(width=6, height=2.2, corner_radius=0.08, color=GRAY_B)
        boxes = VGroup(left_box, right_box).arrange(RIGHT, buff=1.0).shift(DOWN * 0.4)

        left_t = VGroup(
            Text("public guess (array)", font=MONO, font_size=20, color=PRIMARY),
            Text("[amp, x0, y0, FWHMmaj, FWHMmin, theta]", font=MONO, font_size=18),
        ).arrange(DOWN, buff=0.2).move_to(left_box.get_center())

        right_t = VGroup(
            Text("optimizer state", font=MONO, font_size=20, color=SECONDARY),
            Text("[amp, x0, y0, sigma_x, sigma_y, theta]", font=MONO, font_size=18),
        ).arrange(DOWN, buff=0.2).move_to(right_box.get_center())

        arrow = Arrow(left_box.get_right(), right_box.get_left(), buff=0.2, color=ACCENT)
        foot = Text("default behavior: initial_is_fwhm=True (array-form guesses)", font=MONO, font_size=16, color=GRAY_A)
        foot.to_edge(DOWN, buff=0.5)

        self.play(FadeIn(header), run_time=0.8)
        self.play(Create(left_box), Write(left_t), run_time=1.0)
        self.play(GrowArrow(arrow), run_time=0.7)
        self.play(Create(right_box), Write(right_t), run_time=1.0)
        self.play(FadeIn(foot), run_time=0.5)
        self.wait(6.0)


class Scene05_AutoSeedingWorkflow(BaseScene):
    def construct(self):
        header = self.title_block("Auto-seeding workflow")
        pipe = self.pipeline_strip(active_idx=3)

        panel = self.heat_panel(label="noisy plane", color=BLUE_D).scale(1.2).shift(LEFT * 2.5 + DOWN * -0.6)
        filtered = panel.copy().shift(RIGHT * 5)
        filtered[-1].become(Text("retained pixels", font=MONO, font_size=18, color=GRAY_A).next_to(filtered[0], UP, buff=0.12))

        # Overlay hint for masked-out pixels
        mask_overlay = Rectangle(
            width=filtered[0].width * 0.55,
            height=filtered[0].height * 0.45,
            fill_color=WARN,
            fill_opacity=0.25,
            stroke_color=WARN,
            stroke_width=1.5,
        ).move_to(filtered[0].get_center() + RIGHT * 0.5 + DOWN * 0.1)

        # p1 = Dot(filtered[0].get_center() + LEFT * 0.8 + UP * 0.3, color=ACCENT, radius=0.06)
        p2 = Dot(filtered[0].get_center() + RIGHT * 0.6 + DOWN * 0.15, color=ACCENT, radius=0.05)
        # ex = Circle(radius=0.55, color=ACCENT, stroke_opacity=0.8).move_to(p1)
        ex = Circle(radius=0.55, color=ACCENT, stroke_opacity=0.8).move_to(p2)

        # e1 = self.gaussian_ellipse(1.5, 0.85, 0.0, ACCENT).move_to(p1)
        e2 = self.gaussian_ellipse(1.35, 0.75, 0.0, SECONDARY).move_to(p2)
        green = '#39FF14'
        steps = VGroup(
            Text("1) apply mask + thresholds", font=MONO, font_size=18, color=green),
            Text("2) seed offset from median", font=MONO, font_size=18, color=green),
            Text("3) greedy brightest peaks", font=MONO, font_size=18, color=green),
            Text("4) exclusion radius + default widths", font=MONO, font_size=18, color=green),
            Text("5) initial theta = 0", font=MONO, font_size=18, color=green),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).to_corner(DL).shift(DOWN * -0.4)

        med_badge = Text("offset seed: median(retained pixels)", font=MONO, font_size=16, color=GRAY_A)
        med_badge.next_to(filtered, DOWN, buff=0.25)

        self.play(FadeIn(header), run_time=0.8)
        self.play(FadeIn(panel), run_time=0.7)
        self.play(TransformFromCopy(panel, filtered), run_time=0.8)
        self.play(FadeIn(mask_overlay), FadeIn(steps[0]), run_time=0.7)
        self.play(FadeIn(med_badge), FadeIn(steps[1]), run_time=0.6)
        # self.play(FadeIn(p1), FadeIn(steps[2]), run_time=0.6)
        self.play(FadeIn(p2), FadeIn(steps[2]), run_time=0.6)
        self.play(FadeIn(p2), FadeIn(steps[3]), run_time=0.6)
        self.play(Create(ex), run_time=0.6)
        #self.play(Create(e1), Create(e2), FadeIn(steps[4]), run_time=0.8)
        self.play(Create(e2), FadeIn(steps[4]), run_time=0.8)
        self.play(FadeIn(pipe), run_time=0.4)
        self.wait(11.2)


class Scene06_MaskingAndRetainedPixels(BaseScene):
    def construct(self):
        header = self.title_block("Retained pixels define the fit domain")
        pipe = self.pipeline_strip(active_idx=4)

        panel = self.heat_panel(label="input plane", color=BLUE_D).shift(LEFT * 3 + DOWN * 0.2)
        overlays = VGroup(
            Text("user mask", font=MONO, font_size=18, color=SECONDARY),
            Text("min threshold", font=MONO, font_size=18, color=ACCENT),
            Text("max threshold", font=MONO, font_size=18, color=WARN),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(panel, RIGHT, buff=0.8)

        eq = MathTex(
            r"\mathrm{final\_mask}=\mathrm{mask}\ \&\ (data\geq min)\ \&\ (data\leq max)",
            font_size=30,
            color=WHITE,
        ).to_edge(DOWN, buff=0.8)

        # xflat = Text("x_flat", font=MONO, font_size=20, color=PRIMARY)
        # yflat = Text("y_flat", font=MONO, font_size=20, color=SECONDARY)
        # zflat = Text("z_flat", font=MONO, font_size=20, color=ACCENT)
        # flats = VGroup(xflat, yflat, zflat).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_corner(UR).shift(DOWN * 1.5)

        self.play(FadeIn(header), FadeIn(panel), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(o, shift=RIGHT * 0.1) for o in overlays], lag_ratio=0.15), run_time=0.9)
        self.play(Write(eq), run_time=1.0)
        # self.play(LaggedStart(*[GrowFromCenter(f) for f in flats], lag_ratio=0.2), run_time=0.8)
        self.play(FadeIn(pipe), run_time=0.4)
        self.wait(9.9)


class Scene07_CurveFitOptimization(BaseScene):
    def construct(self):
        header = self.title_block("Bounded nonlinear optimization")
        pipe = self.pipeline_strip(active_idx=5)

        # obs = self.heat_panel(label="observed", color=BLUE_D).shift(LEFT * 4 + DOWN * 0.4)
        # mod = self.heat_panel(label="model", color=TEAL_D).shift(DOWN * 0.4)
        # res = self.heat_panel(label="residual", color=RED_D).shift(RIGHT * 4 + DOWN * 0.4)
        scipy = VGroup(
            Text("scipy.optimize.curve_fit", font=MONO, font_size=30)
        ).to_edge(UP, buff=1.2)
        # ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).to_corner(DL).shift(DOWN * -0.4)

        ribbon = RoundedRectangle(width=13.0, height=0.8, corner_radius=0.07, color=PRIMARY)
        # rib_txt = Text("[offset | amp,x0,y0,sx,sy,th | ...]", font=MONO, font_size=20)
        rib_txt = MathTex(r"\mathrm{These\; parameters\; can\; be\; bounded/fixed\; [\; offset\; A\; x_0\; y_0\; [\sigma_x\; \sigma_y]\; ]}", font_size=40)
        rib = VGroup(ribbon, rib_txt).to_edge(UP, buff=2.0)

        bounded_A = MathTex(
            r"\mathrm{Example:\; bound\; amplitude\; in\; range\; \{A:\; [4.2,\; 5.4]\}}",
            font_size=40
        ).to_edge(LEFT, buff=0.4)
        bounded_A_x = MathTex(
                r"\mathrm{Example:\; bound\; amplitude\; in\; range\; \{A:\; [4.2,\; 5.4],\; x:\; [40.5,\; 42.0]\}}",
            font_size=40
        ).to_edge(LEFT, buff=0.4)
        bounded_sigma = MathTex(
                r"\mathrm{Example:\; bound\; \sigma\; (both)\; in\; range\; \{\sigma_x:\; [6.7,\; 7.3],\; \sigma_y:\; [3.5,\; 4.5]\}}",
            font_size=40
        ).to_edge(LEFT, buff=0.4)
        fixed_y = MathTex(
            r"\mathrm{Example:\; fix\; y\; \{y:\; [55.1999999,\; 55.2000001]\}}",
            font_size=40, color="yellow"
        ).to_edge(LEFT, buff=0.4)
        rib_A = VGroup(bounded_A).to_edge(UP, buff=3.3)
        rib_A_x = VGroup(bounded_A_x).to_edge(UP, buff=4.1)
        rib_sigma = VGroup(bounded_sigma).to_edge(UP, buff=4.9)
        rib_y = VGroup(fixed_y).to_edge(UP, buff=5.7)
        # fit_badge = Text("scipy.optimize.curve_fit  (bounds, maxfev)", font=MONO, font_size=18, color=GRAY_A)
        # fit_badge.next_to(mod, DOWN, buff=0.3)

        # e = self.gaussian_ellipse(w=1.6, h=0.9, angle=-0.4, color=ACCENT).move_to(mod[0].get_center() + LEFT * 0.3)

        self.play(FadeIn(header), run_time=0.8)
        self.play(FadeIn(scipy), run_time=0.8)
        # self.play(FadeIn(rib), run_time=0.8)
        # self.play(Create(rib), Write(rib_text), run_time=1.0)
        self.wait(9.0)
        self.play(Create(rib), run_time=1.0)
        self.play(Create(rib_A), run_time=1.5)
        self.play(Create(rib_A_x), run_time=1.5)
        self.play(Create(rib_sigma), run_time=1.5)
        self.wait(3.0)
        self.play(Create(rib_y), run_time=1.5)
        # self.play(FadeIn(obs), FadeIn(mod), FadeIn(res), run_time=0.9)
        # self.play(Create(e), run_time=0.5)

        # pseudo-iterations
        # self.play(e.animate.shift(RIGHT * 0.4).rotate(0.25).stretch(1.12, 0), run_time=0.8)
        # self.play(e.animate.shift(UP * 0.18).stretch(0.9, 1), run_time=0.8)
        # self.play(e.animate.rotate(-0.12).shift(RIGHT * 0.1), run_time=0.8)

        # self.play(FadeIn(fit_badge), run_time=0.5)
        # self.play(res[0].animate.set_fill(color=ORANGE, opacity=0.15), run_time=0.6)
        self.play(FadeIn(pipe), run_time=0.4)
        self.wait(4.0)


class Scene08_OutputsAndDiagnostics(BaseScene):
    def construct(self):
        header = self.title_block("Outputs and diagnostics")
        pipe = self.pipeline_strip(active_idx=6)

        box = RoundedRectangle(width=11.6, height=5.0, corner_radius=0.08, color=GRAY_B).shift(DOWN * 0.2)

        col1 = VGroup(
            Text("component params", font=MONO, font_size=20, color=PRIMARY),
            Text("amplitude", font=MONO, font_size=18),
            Text("x0, y0", font=MONO, font_size=18),
            Text("sigma/FWHM", font=MONO, font_size=18),
            Text("theta", font=MONO, font_size=18),
            Text("offset", font=MONO, font_size=18),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.13)

        col2 = VGroup(
            Text("diagnostics", font=MONO, font_size=20, color=SECONDARY),
            Text("success", font=MONO, font_size=18),
            Text("variance_explained", font=MONO, font_size=18),
            Text("model", font=MONO, font_size=18),
            Text("residual", font=MONO, font_size=18),
            Text("uncertainties (*_err)", font=MONO, font_size=18),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.13)

        cols = VGroup(col1, col2).arrange(RIGHT, buff=2.2).move_to(box.get_center())
        caveat = Text("if covariance is ill-conditioned: *_err may be NaN", font=MONO, font_size=16, color=WARN)
        caveat.next_to(box, DOWN, buff=0.25)

        self.play(FadeIn(header), run_time=0.8)
        self.play(Create(box), run_time=0.7)
        self.play(FadeIn(col1, shift=UP * 0.1), run_time=0.8)
        self.play(FadeIn(col2, shift=UP * 0.1), run_time=0.8)
        self.play(FadeIn(caveat), run_time=0.5)
        self.play(FadeIn(pipe), run_time=0.4)
        self.wait(10.3)


class Scene09_PixelVsWorldCoordinates(BaseScene):
    def construct(self):
        header = self.title_block("Pixel vs world coordinate fitting")
        pipe = self.pipeline_strip(active_idx=7)

        left = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 8, 2],
            x_length=4.5,
            y_length=3.2,
            tips=False,
            axis_config={"color": GRAY_B, "stroke_width": 1.8},
        ).shift(LEFT * 3.5 + DOWN * 0.6)
        right = Axes(
            x_range=[-50, 50, 25],
            y_range=[-40, 40, 20],
            x_length=4.5,
            y_length=3.2,
            tips=False,
            axis_config={"color": GRAY_B, "stroke_width": 1.8},
        ).shift(RIGHT * 3.5 + DOWN * 0.6)

        ltxt = Text("fit frame: pixel", font=MONO, font_size=18, color=ACCENT).next_to(left, UP, buff=0.15)
        rtxt = Text("fit frame: world", font=MONO, font_size=18, color=ACCENT).next_to(right, UP, buff=0.15)

        e1 = self.gaussian_ellipse(1.5, 0.8, 0.3, PRIMARY).move_to(left.c2p(5.3, 3.7))
        e2 = self.gaussian_ellipse(1.8, 0.9, 0.3, PRIMARY).move_to(right.c2p(8, -6))

        vars_txt = VGroup(
            Text("x0_pixel, y0_pixel", font=MONO, font_size=18, color=PRIMARY),
            Text("x0_world, y0_world", font=MONO, font_size=18, color=SECONDARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).to_edge(DOWN, buff=0.80)

        self.play(FadeIn(header), run_time=0.8)
        self.play(Create(left), Create(right), run_time=0.8)
        self.play(FadeIn(ltxt), FadeIn(rtxt), run_time=0.5)
        self.play(Create(e1), Create(e2), run_time=0.8)
        self.play(FadeIn(vars_txt), run_time=0.6)
        self.play(FadeIn(pipe), run_time=0.4)
        self.wait(6.5 + 19.2 + 4.0)

"""
class Scene10_LimitationsAndRoadmap(BaseScene):
    def construct(self):
        header = self.title_block("Limitations and roadmap")
        pipe = self.pipeline_strip(active_idx=8)

        cases = VGroup(
            RoundedRectangle(width=3.2, height=2.1, corner_radius=0.08, color=SECONDARY),
            RoundedRectangle(width=3.2, height=2.1, corner_radius=0.08, color=ACCENT),
            RoundedRectangle(width=3.2, height=2.1, corner_radius=0.08, color=WARN),
        ).arrange(RIGHT, buff=0.55).shift(UP * 0.2)

        labels = VGroup(
            Text("isolated peaks", font=MONO, font_size=18, color=SECONDARY),
            Text("blended peaks", font=MONO, font_size=18, color=ACCENT),
            Text("non-Gaussian", font=MONO, font_size=18, color=WARN),
        )
        for i, lab in enumerate(labels):
            lab.next_to(cases[i], UP, buff=0.12)

        now = RoundedRectangle(width=4.4, height=1.0, corner_radius=0.08, color=PRIMARY).shift(LEFT * 3 + DOWN * 2.1)
        nxt = RoundedRectangle(width=4.6, height=1.0, corner_radius=0.08, color=SECONDARY).shift(RIGHT * 3 + DOWN * 2.1)
        now_t = Text("current: generic fitter", font=MONO, font_size=18).move_to(now.get_center())
        nxt_t = Text("next: xradio metadata-aware layer", font=MONO, font_size=18).move_to(nxt.get_center())
        arr = Arrow(now.get_right(), nxt.get_left(), buff=0.15, color=ACCENT)

        summary = VGroup(
            Text("1) choose fit plane", font=MONO, font_size=16),
            Text("2) retain trusted pixels", font=MONO, font_size=16),
            Text("3) seed offset + peaks", font=MONO, font_size=16),
            Text("4) optimize multi-Gaussian", font=MONO, font_size=16),
            Text("5) inspect residuals", font=MONO, font_size=16),
            Text("6) interpret in context", font=MONO, font_size=16),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).to_corner(DL).shift(RIGHT * 0.4 + UP * 0.35)

        self.play(FadeIn(header), run_time=0.8)
        self.play(LaggedStart(*[Create(c) for c in cases], lag_ratio=0.2), run_time=1.0)
        self.play(FadeIn(labels), run_time=0.6)
        self.play(Create(now), Create(nxt), Write(now_t), Write(nxt_t), GrowArrow(arr), run_time=1.1)
        self.play(FadeIn(summary, shift=UP * 0.1), run_time=0.8)
        self.play(FadeIn(pipe), run_time=0.4)
        self.wait(19.2)
"""
