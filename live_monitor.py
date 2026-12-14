"""Real-time simulated BH1750 light sensor telemetry monitor."""

import random
from collections import deque
from datetime import datetime

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from theme import (
    ACCENT,
    ACCENT_HOVER,
    BORDER,
    BORDER_ACTIVE,
    DANGER,
    DANGER_HOVER,
    RADIUS_CARD,
    RADIUS_PILL,
    SPACE_1,
    SPACE_2,
    SPACE_3,
    SPACE_4,
    SPACE_5,
    SUCCESS,
    SUCCESS_BG,
    SUCCESS_HOVER,
    SURFACE,
    SURFACE_ALT,
    SURFACE_HOVER,
    TELEMETRY,
    TEXT,
    TEXT_MUTED,
    TEXT_SECONDARY,
    WARNING,
    configure_matplotlib_theme,
    sf_font,
)


class LiveMonitor(ctk.CTkFrame):
    """Live simulated illuminance monitor with smooth interpolated telemetry."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        configure_matplotlib_theme()

        self.running = False
        self.after_id = None
        self.anim_after_id = None

        self.lux = 12000
        self.threshold = 20000
        self.sample_count = 0
        self.peak_lux = 12000

        self.history = deque([self.lux], maxlen=40)
        self.timestamps = deque([0], maxlen=40)

        # Animation state for smooth 30fps segment & axis interpolation
        self._anim_step = 0
        self._anim_total_steps = 14
        self._prev_lux = self.lux
        self._target_lux = self.lux
        self._y_min = 0.0
        self._y_max = 26000.0
        self._fill_poly = None

        self.create_interface()
        self.update_display(animate=False)

    def create_interface(self):
        # Header row
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(SPACE_2, SPACE_4))

        title_col = ctk.CTkFrame(header, fg_color="transparent")
        title_col.pack(side="left")

        ctk.CTkLabel(
            title_col,
            text="Live Monitoring",
            font=sf_font(28, "bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_col,
            text="Simulated BH1750 visible-light telemetry stream",
            font=sf_font(13),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", pady=(SPACE_1, 0))

        self.status_badge = ctk.CTkFrame(
            header,
            fg_color=SURFACE_ALT,
            corner_radius=RADIUS_PILL,
            border_width=1,
            border_color=BORDER,
            height=32,
        )
        self.status_badge.pack(side="right", anchor="n", pady=SPACE_1)

        self.status_label = ctk.CTkLabel(
            self.status_badge,
            text="Standby",
            text_color=TEXT_SECONDARY,
            font=sf_font(12, "bold"),
        )
        self.status_label.pack(padx=SPACE_4, pady=SPACE_1)

        # 3-card telemetry strip
        metrics = ctk.CTkFrame(self, fg_color="transparent")
        metrics.pack(fill="x", pady=(0, SPACE_4))
        metrics.grid_columnconfigure((0, 1, 2), weight=1)

        # Card 1: Current Illuminance
        c1 = self._make_card(metrics, 0, padx=(0, SPACE_2))
        ctk.CTkLabel(
            c1,
            text="Illuminance",
            font=sf_font(12),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=SPACE_4, pady=(SPACE_4, SPACE_1))

        self.lux_label = ctk.CTkLabel(
            c1,
            text="12,000 lux",
            font=sf_font(28, "bold", mono=True),
            text_color=TEXT,
        )
        self.lux_label.pack(anchor="w", padx=SPACE_4, pady=(0, SPACE_4))

        # Card 2: Virtual LED
        c2 = self._make_card(metrics, 1, padx=SPACE_2)
        ctk.CTkLabel(
            c2,
            text="Virtual LED",
            font=sf_font(12),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=SPACE_4, pady=(SPACE_4, SPACE_1))

        self.led_label = ctk.CTkLabel(
            c2,
            text="Off",
            font=sf_font(28, "bold"),
            text_color=TEXT_SECONDARY,
        )
        self.led_label.pack(anchor="w", padx=SPACE_4, pady=(0, SPACE_4))

        # Card 3: Session Peak
        c3 = self._make_card(metrics, 2, padx=(SPACE_2, 0))
        ctk.CTkLabel(
            c3,
            text="Session Peak",
            font=sf_font(12),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=SPACE_4, pady=(SPACE_4, SPACE_1))

        self.peak_label = ctk.CTkLabel(
            c3,
            text="12,000 lux",
            font=sf_font(28, "bold", mono=True),
            text_color=TEXT,
        )
        self.peak_label.pack(anchor="w", padx=SPACE_4, pady=(0, SPACE_4))

        # Controls + Threshold Bar
        controls_card = ctk.CTkFrame(
            self,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        controls_card.pack(fill="x", pady=(0, SPACE_4))

        controls_inner = ctk.CTkFrame(controls_card, fg_color="transparent")
        controls_inner.pack(fill="x", padx=SPACE_4, pady=SPACE_3)

        self.start_button = ctk.CTkButton(
            controls_inner,
            text="Start Monitoring",
            height=40,
            corner_radius=RADIUS_PILL,
            fg_color=SUCCESS,
            hover_color=SUCCESS_HOVER,
            text_color=TEXT,
            font=sf_font(13, "bold"),
            command=self.start_monitoring,
        )
        self.start_button.pack(side="left", padx=(0, SPACE_2))

        self.stop_button = ctk.CTkButton(
            controls_inner,
            text="Stop",
            height=40,
            width=96,
            corner_radius=RADIUS_PILL,
            fg_color=DANGER,
            hover_color=DANGER_HOVER,
            text_color=TEXT,
            font=sf_font(13, "bold"),
            command=self.stop_monitoring,
            state="disabled",
        )
        self.stop_button.pack(side="left", padx=(0, SPACE_2))

        self.spike_button = ctk.CTkButton(
            controls_inner,
            text="Inject Flare Spike",
            height=40,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE_ALT,
            hover_color=SURFACE_HOVER,
            border_width=1,
            border_color=BORDER_ACTIVE,
            text_color=TEXT,
            font=sf_font(13, "bold"),
            command=self.inject_spike,
        )
        self.spike_button.pack(side="left", padx=(0, SPACE_2))

        self.reset_button = ctk.CTkButton(
            controls_inner,
            text="Reset",
            height=40,
            width=88,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE_ALT,
            hover_color=SURFACE_HOVER,
            border_width=1,
            border_color=BORDER,
            text_color=TEXT_SECONDARY,
            font=sf_font(13),
            command=self.reset_stream,
        )
        self.reset_button.pack(side="left")

        # Threshold slider on the right of controls card
        thresh_box = ctk.CTkFrame(controls_inner, fg_color="transparent")
        thresh_box.pack(side="right", fill="x", expand=True, padx=(SPACE_5, 0))

        thresh_top = ctk.CTkFrame(thresh_box, fg_color="transparent")
        thresh_top.pack(fill="x")

        ctk.CTkLabel(
            thresh_top,
            text="Activation Threshold",
            font=sf_font(12),
            text_color=TEXT_SECONDARY,
        ).pack(side="left")

        self.threshold_label = ctk.CTkLabel(
            thresh_top,
            text=f"{self.threshold:,} lux",
            font=sf_font(12, "bold", mono=True),
            text_color=WARNING,
        )
        self.threshold_label.pack(side="right")

        self.threshold_slider = ctk.CTkSlider(
            thresh_box,
            from_=1000,
            to=50000,
            number_of_steps=49,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
            command=self.change_threshold,
        )
        self.threshold_slider.set(self.threshold)
        self.threshold_slider.pack(fill="x", pady=(SPACE_1, 0))

        # Chart card
        self.create_chart()

        # Footer meta
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", pady=(SPACE_2, 0))

        self.time_label = ctk.CTkLabel(
            footer,
            text="Last updated: --",
            text_color=TEXT_MUTED,
            font=sf_font(12),
        )
        self.time_label.pack(side="left")

        ctk.CTkLabel(
            footer,
            text="Simulated sensor stream • No hardware connected",
            text_color=TEXT_MUTED,
            font=sf_font(12),
        ).pack(side="right")

    def _make_card(self, parent, col, padx):
        card = ctk.CTkFrame(
            parent,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        card.grid(row=0, column=col, padx=padx, sticky="nsew")
        return card

    def create_chart(self):
        chart_frame = ctk.CTkFrame(
            self,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        chart_frame.pack(fill="both", expand=True)

        self.figure = Figure(figsize=(8, 3.2), dpi=100, facecolor=SURFACE)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor(SURFACE)

        self.ax.set_title(
            "Illuminance Telemetry",
            color=TEXT,
            fontsize=13,
            fontweight="bold",
            loc="left",
            pad=12,
        )
        self.ax.set_xlabel("Sample", color=TEXT_SECONDARY, fontsize=11)
        self.ax.set_ylabel("Lux", color=TEXT_SECONDARY, fontsize=11)
        self.ax.tick_params(colors=TEXT_SECONDARY, labelsize=10)
        self.ax.grid(True, linestyle="-", alpha=0.35)

        for spine in ("top", "right"):
            self.ax.spines[spine].set_visible(False)
        for spine in ("bottom", "left"):
            self.ax.spines[spine].set_color(BORDER)

        # Persistent artists for flicker-free smooth updates
        (self.line,) = self.ax.plot(
            [], [], color=TELEMETRY, linewidth=2.2, label="Illuminance", zorder=3
        )
        (self.head_marker,) = self.ax.plot(
            [], [], marker="o", markersize=6, color=TELEMETRY,
            markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=4
        )
        self.thresh_line = self.ax.axhline(
            self.threshold,
            color=WARNING,
            linestyle="--",
            linewidth=1.5,
            label="Threshold",
            zorder=2,
        )

        self.ax.legend(
            loc="upper left",
            frameon=True,
            facecolor=SURFACE_ALT,
            edgecolor=BORDER,
            labelcolor=TEXT,
            fontsize=10,
        )

        self.figure.subplots_adjust(left=0.09, right=0.97, top=0.86, bottom=0.16)

        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=SPACE_3, pady=SPACE_3
        )

    def start_monitoring(self):
        if self.running:
            return
        self.running = True
        self.status_badge.configure(fg_color=SUCCESS_BG, border_color=SUCCESS)
        self.status_label.configure(text="Monitoring Active", text_color=SUCCESS)
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.generate_reading()

    def stop_monitoring(self):
        self.running = False
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.status_badge.configure(fg_color=SURFACE_ALT, border_color=BORDER)
        self.status_label.configure(text="Standby", text_color=TEXT_SECONDARY)
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def inject_spike(self):
        """Inject a simulated solar-flare lux spike to test threshold crossing."""
        self._prev_lux = self.lux
        self.lux = min(65535, max(self.threshold + 8500, self.lux + 18000))
        self.peak_lux = max(self.peak_lux, self.lux)
        self.sample_count += 1
        self.history.append(self.lux)
        self.timestamps.append(self.sample_count)
        self.update_display(animate=True)

    def reset_stream(self):
        self._cancel_anim()
        self.lux = 12000
        self.peak_lux = 12000
        self.sample_count = 0
        self._prev_lux = self.lux
        self._target_lux = self.lux
        self.history = deque([self.lux], maxlen=40)
        self.timestamps = deque([0], maxlen=40)
        self.update_display(animate=False)

    def generate_reading(self):
        if not self.running:
            return

        self._prev_lux = self.lux
        change = random.randint(-1200, 1200)
        self.lux = max(0, min(65535, self.lux + change))
        self.peak_lux = max(self.peak_lux, self.lux)
        self.sample_count += 1

        self.history.append(self.lux)
        self.timestamps.append(self.sample_count)

        self.update_display(animate=True)
        self.after_id = self.after(1000, self.generate_reading)

    def update_display(self, animate: bool = True):
        self.lux_label.configure(text=f"{self.lux:,} lux")
        self.peak_label.configure(text=f"{self.peak_lux:,} lux")

        if self.lux >= self.threshold:
            self.led_label.configure(text="On (Alert)", text_color=DANGER)
            self.lux_label.configure(text_color=DANGER)
        else:
            self.led_label.configure(text="Off", text_color=SUCCESS)
            self.lux_label.configure(text_color=TEXT)

        self.threshold_label.configure(text=f"{self.threshold:,} lux")
        self.time_label.configure(
            text=f"Last updated: {datetime.now().strftime('%H:%M:%S')}"
        )

        self.thresh_line.set_ydata([self.threshold, self.threshold])

        if animate and len(self.history) >= 2:
            self._start_chart_animation()
        else:
            self._render_chart_frame(1.0)

    def _cancel_anim(self):
        if self.anim_after_id is not None:
            self.after_cancel(self.anim_after_id)
            self.anim_after_id = None

    def _start_chart_animation(self):
        self._cancel_anim()
        self._anim_step = 0
        self._target_lux = self.lux
        self._step_chart_animation()

    def _step_chart_animation(self):
        self._anim_step += 1
        t = min(1.0, self._anim_step / self._anim_total_steps)
        # Cubic ease-out for SpaceX-style smooth telemetry glide
        eased = 1.0 - (1.0 - t) ** 3
        self._render_chart_frame(eased)

        if self._anim_step < self._anim_total_steps:
            self.anim_after_id = self.after(28, self._step_chart_animation)
        else:
            self.anim_after_id = None

    def _render_chart_frame(self, progress: float):
        xs = list(self.timestamps)
        ys = list(self.history)

        if len(ys) >= 2 and progress < 1.0:
            interp_y = self._prev_lux + (self._target_lux - self._prev_lux) * progress
            ys_render = ys[:-1] + [interp_y]
        else:
            ys_render = ys

        self.line.set_data(xs, ys_render)
        if xs:
            self.head_marker.set_data([xs[-1]], [ys_render[-1]])
            head_color = DANGER if ys_render[-1] >= self.threshold else TELEMETRY
            self.head_marker.set_color(head_color)

        # Update translucent area fill cleanly
        if self._fill_poly is not None:
            self._fill_poly.remove()
            self._fill_poly = None
        if len(xs) >= 2:
            self._fill_poly = self.ax.fill_between(
                xs, ys_render, 0, color=TELEMETRY, alpha=0.07, zorder=1
            )

        # Smooth X & Y axis scaling
        if len(xs) == 1:
            self.ax.set_xlim(xs[0] - 1, xs[0] + 5)
        else:
            self.ax.set_xlim(xs[0], max(xs[-1], xs[0] + 5))

        data_max = max(max(ys_render), self.threshold)
        target_y_max = max(5000.0, data_max * 1.18)
        self._y_max += (target_y_max - self._y_max) * (0.35 if progress < 1.0 else 1.0)
        self.ax.set_ylim(0, self._y_max)

        self.canvas.draw_idle()

    def change_threshold(self, value):
        self.threshold = int(value)
        self.update_display(animate=False)

    def destroy(self):
        self.stop_monitoring()
        self._cancel_anim()
        super().destroy()
