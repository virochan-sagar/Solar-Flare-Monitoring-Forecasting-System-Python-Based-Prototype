
from tkinter import filedialog, ttk

import customtkinter as ctk
import numpy as np
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from flare_detector import FlareDetector
from live_monitor import LiveMonitor
from sensor_simulator import SensorSimulator
from theme import (
    ACCENT,
    ACCENT_HOVER,
    BG,
    BORDER,
    BORDER_ACTIVE,
    DANGER,
    RADIUS_CARD,
    RADIUS_INNER,
    RADIUS_PILL,
    SIDEBAR,
    SPACE_1,
    SPACE_2,
    SPACE_3,
    SPACE_4,
    SPACE_5,
    SPACE_6,
    SUCCESS,
    SURFACE,
    SURFACE_ALT,
    SURFACE_HOVER,
    TELEMETRY,
    TEXT,
    TEXT_MUTED,
    TEXT_SECONDARY,
    VIOLET,
    WARNING,
    configure_matplotlib_theme,
    sf_font,
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SolarFlareApp(ctk.CTk):
    """Main application window for the Solar Flare Monitor."""

    def __init__(self):
        super().__init__()

        configure_matplotlib_theme()

        self.title("Solar Flare Monitor")
        self.geometry("1240x780")
        self.minsize(1000, 660)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Shared detector state across Dashboard, Analysis, and Results
        self.detector = FlareDetector()
        self.detector.load_demo_data()
        self.detector.analyze()
        self.dataset_label = "Demo dataset"

        self.nav_buttons = {}
        self.active_nav = None
        self._analysis_anim_id = None

        self.create_sidebar()
        self.create_main_area()
        self.show_dashboard()

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    def create_sidebar(self):
        sidebar_container = ctk.CTkFrame(
            self, width=240, corner_radius=0, fg_color=SIDEBAR
        )
        sidebar_container.grid(row=0, column=0, sticky="nsew")
        sidebar_container.grid_propagate(False)

        # Right 1px crisp border
        ctk.CTkFrame(
            sidebar_container, width=1, corner_radius=0, fg_color=BORDER
        ).pack(side="right", fill="y")

        self.sidebar = ctk.CTkFrame(
            sidebar_container, corner_radius=0, fg_color="transparent"
        )
        self.sidebar.pack(side="left", fill="both", expand=True)

        # Brand Header (no tiny all-caps, no overused eyebrows)
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=SPACE_5, pady=(SPACE_6, SPACE_4))

        ctk.CTkLabel(
            brand,
            text="Solar Flare",
            font=sf_font(22, "bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand,
            text="Telemetry Console",
            font=sf_font(13),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", pady=(SPACE_1, 0))

        ctk.CTkFrame(self.sidebar, height=1, fg_color=BORDER).pack(
            fill="x", padx=SPACE_5, pady=(SPACE_2, SPACE_4)
        )

        nav_items = [
            ("dashboard", "Dashboard", self.show_dashboard),
            ("sensor", "Sensor Simulation", self.show_sensor),
            ("analysis", "X-ray Analysis", self.show_analysis),
            ("results", "Detection Results", self.show_results),
            ("live", "Live Monitoring", self.show_live_monitor),
        ]

        for key, label, cmd in nav_items:
            self.nav_button(key, label, cmd)

        ctk.CTkFrame(self.sidebar, fg_color="transparent").pack(expand=True)

        # Clean footer
        footer = ctk.CTkFrame(
            self.sidebar,
            fg_color=SURFACE,
            corner_radius=RADIUS_INNER,
            border_width=1,
            border_color=BORDER,
        )
        footer.pack(fill="x", padx=SPACE_4, pady=SPACE_4)

        ctk.CTkLabel(
            footer,
            text="Prototype v1.0",
            font=sf_font(12, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=SPACE_3, pady=(SPACE_3, 0))

        ctk.CTkLabel(
            footer,
            text="Software Demonstration",
            font=sf_font(12),
            text_color=ACCENT,
        ).pack(anchor="w", padx=SPACE_3, pady=(SPACE_1, SPACE_3))

    def nav_button(self, key: str, text: str, command):
        button = ctk.CTkButton(
            self.sidebar,
            text=text,
            command=command,
            height=40,
            corner_radius=RADIUS_PILL,
            fg_color="transparent",
            hover_color=SURFACE_ALT,
            border_width=0,
            border_color=BORDER,
            text_color=TEXT_SECONDARY,
            anchor="w",
            font=sf_font(13, "bold"),
        )
        button.pack(fill="x", padx=SPACE_4, pady=SPACE_1)
        self.nav_buttons[key] = button

    def set_active_nav(self, active_key: str):
        self.active_nav = active_key
        for key, btn in self.nav_buttons.items():
            if key == active_key:
                btn.configure(
                    fg_color=SURFACE_ALT,
                    hover_color=SURFACE_ALT,
                    border_width=1,
                    border_color=BORDER_ACTIVE,
                    text_color=TEXT,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=SURFACE_ALT,
                    border_width=0,
                    text_color=TEXT_SECONDARY,
                )

    # --------------------------------------------------
    # MAIN AREA
    # --------------------------------------------------

    def create_main_area(self):
        self.main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.main.grid(
            row=0, column=1, sticky="nsew", padx=SPACE_6, pady=SPACE_5
        )
        self.main.grid_columnconfigure(0, weight=1)

    def clear_main(self):
        if self._analysis_anim_id is not None:
            self.after_cancel(self._analysis_anim_id)
            self._analysis_anim_id = None
        for widget in self.main.winfo_children():
            widget.destroy()

    def page_heading(self, title: str, subtitle: str, badge_text: str | None = None):
        header = ctk.CTkFrame(self.main, fg_color="transparent")
        header.pack(fill="x", pady=(SPACE_2, SPACE_5))

        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left")

        ctk.CTkLabel(
            left,
            text=title,
            font=sf_font(28, "bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text=subtitle,
            font=sf_font(13),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", pady=(SPACE_1, 0))

        if badge_text:
            badge = ctk.CTkFrame(
                header,
                fg_color=SURFACE,
                corner_radius=RADIUS_PILL,
                border_width=1,
                border_color=BORDER,
            )
            badge.pack(side="right", anchor="n", pady=SPACE_1)

            ctk.CTkLabel(
                badge,
                text=badge_text,
                font=sf_font(12, "bold"),
                text_color=TEXT_SECONDARY,
            ).pack(padx=SPACE_4, pady=SPACE_1)

        return header

    # --------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------

    def show_dashboard(self):
        self.set_active_nav("dashboard")
        self.clear_main()

        self.page_heading(
            "System Overview",
            "Solar monitoring and X-ray telemetry dashboard",
            badge_text="Simulation Mode",
        )

        summary = self.detector.get_summary()
        peak_intensity = (
            round(float(self.detector.results["Intensity"].max()), 2)
            if self.detector.results is not None
            else 0.0
        )
        flagged_count = summary["flagged_count"] if summary else 0

        # Metric cards
        metrics = ctk.CTkFrame(self.main, fg_color="transparent")
        metrics.pack(fill="x", pady=(0, SPACE_4))
        metrics.grid_columnconfigure((0, 1, 2), weight=1)

        self.metric_card(
            metrics,
            0,
            "Light Intensity",
            "12,450 lux",
            "Simulated BH1750 baseline",
            ACCENT,
            padx=(0, SPACE_2),
        )
        self.metric_card(
            metrics,
            1,
            "Peak X-ray Intensity",
            f"{peak_intensity}",
            f"Source: {self.dataset_label}",
            VIOLET,
            padx=SPACE_2,
        )
        self.metric_card(
            metrics,
            2,
            "Flagged Readings",
            f"{flagged_count} Detected" if flagged_count > 0 else "Nominal",
            f"Threshold: {summary['threshold']}" if summary else "Ready",
            WARNING if flagged_count > 0 else SUCCESS,
            padx=(SPACE_2, 0),
        )

        # Quick actions strip
        actions = ctk.CTkFrame(self.main, fg_color="transparent")
        actions.pack(fill="x", pady=(0, SPACE_4))

        ctk.CTkButton(
            actions,
            text="Open Live Monitor",
            height=40,
            corner_radius=RADIUS_PILL,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color=BG,
            font=sf_font(13, "bold"),
            command=self.show_live_monitor,
        ).pack(side="left", padx=(0, SPACE_2))

        ctk.CTkButton(
            actions,
            text="Run X-ray Analysis",
            height=40,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE,
            hover_color=SURFACE_HOVER,
            border_width=1,
            border_color=BORDER,
            text_color=TEXT,
            font=sf_font(13, "bold"),
            command=self.show_analysis,
        ).pack(side="left", padx=(0, SPACE_2))

        ctk.CTkButton(
            actions,
            text="Sensor Simulator",
            height=40,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE,
            hover_color=SURFACE_HOVER,
            border_width=1,
            border_color=BORDER,
            text_color=TEXT,
            font=sf_font(13, "bold"),
            command=self.show_sensor,
        ).pack(side="left")

        # Interactive Monitoring Pipeline
        section = ctk.CTkFrame(
            self.main,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        section.pack(fill="both", expand=True)

        ctk.CTkLabel(
            section,
            text="Monitoring Pipeline",
            font=sf_font(18, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=SPACE_5, pady=(SPACE_5, SPACE_3))

        steps = [
            (
                "01",
                "Light Sensor Simulation",
                "Interactive BH1750 visible-light readings and threshold triggers",
                self.show_sensor,
            ),
            (
                "02",
                "X-ray Data Processing",
                "Load intensity time-series and compute robust MAD baseline",
                self.show_analysis,
            ),
            (
                "03",
                "Detection Results",
                "Inspect flagged flare-like anomalies and export readings",
                self.show_results,
            ),
            (
                "04",
                "Live Telemetry Stream",
                "Real-time animated illuminance chart with spike injection",
                self.show_live_monitor,
            ),
        ]

        for number, title, description, target_cmd in steps:
            row = ctk.CTkFrame(
                section,
                fg_color=SURFACE_ALT,
                corner_radius=RADIUS_INNER,
                border_width=1,
                border_color=BORDER,
                cursor="hand2",
            )
            row.pack(fill="x", padx=SPACE_5, pady=SPACE_1)

            num_lbl = ctk.CTkLabel(
                row,
                text=number,
                text_color=ACCENT,
                font=sf_font(15, "bold", mono=True),
                width=44,
            )
            num_lbl.pack(side="left", padx=(SPACE_3, SPACE_2), pady=SPACE_3)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, pady=SPACE_2)

            t_lbl = ctk.CTkLabel(
                info, text=title, text_color=TEXT, font=sf_font(14, "bold")
            )
            t_lbl.pack(anchor="w")

            d_lbl = ctk.CTkLabel(
                info,
                text=description,
                text_color=TEXT_SECONDARY,
                font=sf_font(12),
            )
            d_lbl.pack(anchor="w")

            arrow_lbl = ctk.CTkLabel(
                row,
                text="Open →",
                text_color=ACCENT,
                font=sf_font(12, "bold"),
            )
            arrow_lbl.pack(side="right", padx=SPACE_4)

            for widget in (row, num_lbl, info, t_lbl, d_lbl, arrow_lbl):
                widget.bind("<Button-1>", lambda _e, fn=target_cmd: fn())

    def metric_card(self, parent, column, title, value, description, color, padx):
        card = ctk.CTkFrame(
            parent,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        card.grid(row=0, column=column, padx=padx, sticky="nsew")

        ctk.CTkLabel(
            card,
            text=title,
            font=sf_font(12),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=SPACE_5, pady=(SPACE_4, SPACE_1))

        ctk.CTkLabel(
            card,
            text=value,
            font=sf_font(26, "bold", mono=True),
            text_color=color,
        ).pack(anchor="w", padx=SPACE_5)

        ctk.CTkLabel(
            card,
            text=description,
            font=sf_font(12),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=SPACE_5, pady=(SPACE_1, SPACE_4))

    # --------------------------------------------------
    # SENSOR SIMULATION
    # --------------------------------------------------

    def show_sensor(self):
        self.set_active_nav("sensor")
        self.clear_main()
        SensorSimulator(self.main)

    # --------------------------------------------------
    # X-RAY ANALYSIS (WITH SMOOTH CURVE ANIMATION)
    # --------------------------------------------------

    def show_analysis(self):
        self.set_active_nav("analysis")
        self.clear_main()

        header = self.page_heading(
            "X-ray Analysis",
            "Statistical detection of unusual solar X-ray intensity readings",
        )

        # Action pills in header
        btn_row = ctk.CTkFrame(header, fg_color="transparent")
        btn_row.pack(side="right", anchor="n", pady=SPACE_1)

        ctk.CTkButton(
            btn_row,
            text="Load CSV",
            height=36,
            width=100,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE,
            hover_color=SURFACE_HOVER,
            border_width=1,
            border_color=BORDER,
            text_color=TEXT,
            font=sf_font(12, "bold"),
            command=self._load_csv_dataset,
        ).pack(side="left", padx=(0, SPACE_2))

        ctk.CTkButton(
            btn_row,
            text="Replay",
            height=36,
            width=88,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE_ALT,
            hover_color=SURFACE_HOVER,
            border_width=1,
            border_color=BORDER_ACTIVE,
            text_color=TEXT,
            font=sf_font(12, "bold"),
            command=self.show_analysis,
        ).pack(side="left")

        results = self.detector.analyze()
        summary = self.detector.get_summary()

        # 4 metric cards
        metrics_frame = ctk.CTkFrame(self.main, fg_color="transparent")
        metrics_frame.pack(fill="x", pady=(0, SPACE_3))
        metrics_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        metrics = [
            ("Background", summary["background"], ACCENT),
            ("MAD", summary["mad"], TEXT),
            ("Threshold", summary["threshold"], WARNING),
            (
                "Flagged Readings",
                summary["flagged_count"],
                DANGER if summary["flagged_count"] > 0 else SUCCESS,
            ),
        ]

        for idx, (title, value, color) in enumerate(metrics):
            padx = (0, SPACE_2) if idx == 0 else ((SPACE_2, 0) if idx == 3 else SPACE_2)
            card = ctk.CTkFrame(
                metrics_frame,
                corner_radius=RADIUS_CARD,
                fg_color=SURFACE,
                border_width=1,
                border_color=BORDER,
            )
            card.grid(row=0, column=idx, padx=padx, sticky="nsew")

            ctk.CTkLabel(
                card,
                text=title,
                font=sf_font(12),
                text_color=TEXT_SECONDARY,
            ).pack(anchor="w", padx=SPACE_4, pady=(SPACE_3, SPACE_1))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=sf_font(24, "bold", mono=True),
                text_color=color,
            ).pack(anchor="w", padx=SPACE_4, pady=(0, SPACE_3))

        # Status pill banner (calm surface, no harsh glowing border)
        has_flare = summary["flagged_count"] > 0
        status_fg = WARNING if has_flare else SUCCESS
        status_text = (
            f"Possible flare-like increase detected ({summary['flagged_count']} readings above threshold)"
            if has_flare
            else "No threshold crossing detected"
        )

        status_frame = ctk.CTkFrame(
            self.main,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
        )
        status_frame.pack(fill="x", pady=(0, SPACE_4))

        ctk.CTkLabel(
            status_frame,
            text=status_text,
            font=sf_font(13, "bold"),
            text_color=status_fg,
        ).pack(anchor="w", padx=SPACE_4, pady=SPACE_2)

        # Graph card
        graph_frame = ctk.CTkFrame(
            self.main,
            corner_radius=RADIUS_CARD,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
        )
        graph_frame.pack(fill="both", expand=True, pady=(0, SPACE_2))

        figure = Figure(figsize=(8, 3.8), dpi=100, facecolor=SURFACE)
        ax = figure.add_subplot(111)
        ax.set_facecolor(SURFACE)

        xs = results["Time"].to_numpy(dtype=float)
        ys = results["Intensity"].to_numpy(dtype=float)
        flagged = results[results["Possible_Flare"]]

        # Dense interpolation for silky-smooth left-to-right draw animation
        dense_x = np.linspace(xs[0], xs[-1], max(120, len(xs) * 12))
        dense_y = np.interp(dense_x, xs, ys)

        ax.set_title(
            "Solar X-ray Intensity Analysis",
            color=TEXT,
            fontsize=13,
            fontweight="bold",
            loc="left",
            pad=12,
        )
        ax.set_xlabel("Time / Sample Number", color=TEXT_SECONDARY, fontsize=11)
        ax.set_ylabel("X-ray Intensity", color=TEXT_SECONDARY, fontsize=11)
        ax.tick_params(colors=TEXT_SECONDARY, labelsize=10)
        ax.grid(True, linestyle="-", alpha=0.35)

        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("bottom", "left"):
            ax.spines[spine].set_color(BORDER)

        y_min = min(0.0, float(ys.min()) * 0.9)
        y_max = max(float(ys.max()), float(summary["threshold"])) * 1.15
        x_pad = max(0.3, (xs[-1] - xs[0]) * 0.03)
        ax.set_xlim(xs[0] - x_pad, xs[-1] + x_pad)
        ax.set_ylim(y_min, y_max)

        (line_artist,) = ax.plot(
            [], [], color=TELEMETRY, linewidth=2.2, label="X-ray intensity", zorder=3
        )
        (marker_artist,) = ax.plot(
            [], [], linestyle="None", marker="o", markersize=4.5,
            color=TELEMETRY, zorder=4
        )
        thresh_artist = ax.axhline(
            summary["threshold"],
            color=WARNING,
            linestyle="--",
            linewidth=1.5,
            alpha=0.0,
            label="Detection threshold",
            zorder=2,
        )
        flagged_scatter = ax.scatter(
            [], [], color=DANGER, edgecolor=SURFACE, linewidth=1.2,
            s=80, zorder=5, label="Flagged readings"
        )

        ax.legend(
            loc="upper left",
            frameon=True,
            facecolor=SURFACE_ALT,
            edgecolor=BORDER,
            labelcolor=TEXT,
            fontsize=10,
        )
        figure.subplots_adjust(left=0.08, right=0.97, top=0.87, bottom=0.15)

        canvas = FigureCanvasTkAgg(figure, master=graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=SPACE_3, pady=SPACE_3
        )

        # Footer caption
        ctk.CTkLabel(
            self.main,
            text=f"Source: {self.dataset_label} • Robust median + 3×1.4826×MAD threshold",
            font=sf_font(12),
            text_color=TEXT_MUTED,
        ).pack(anchor="w")

        # Animate curve left-to-right
        anim_state = {"step": 0, "total": 34, "fill": None}

        def animate_step():
            anim_state["step"] += 1
            t = min(1.0, anim_state["step"] / anim_state["total"])
            eased = 1.0 - (1.0 - t) ** 3

            count = max(2, int(round(eased * len(dense_x))))  # noqa: RUF046
            cur_x = dense_x[:count]
            cur_y = dense_y[:count]

            line_artist.set_data(cur_x, cur_y)

            # Show original sample dots as the wave passes them
            passed = xs <= cur_x[-1]
            marker_artist.set_data(xs[passed], ys[passed])

            if anim_state["fill"] is not None:
                anim_state["fill"].remove()
            anim_state["fill"] = ax.fill_between(
                cur_x, cur_y, y_min, color=TELEMETRY, alpha=0.07, zorder=1
            )

            # Fade in threshold & flagged points near completion
            if t > 0.65:
                sub_t = min(1.0, (t - 0.65) / 0.35)
                thresh_artist.set_alpha(sub_t)
                if len(flagged) > 0:
                    f_passed = flagged["Time"].to_numpy() <= cur_x[-1]
                    if f_passed.any():
                        pts = np.column_stack([
                            flagged["Time"].to_numpy()[f_passed],
                            flagged["Intensity"].to_numpy()[f_passed],
                        ])
                        flagged_scatter.set_offsets(pts)

            canvas.draw_idle()

            if anim_state["step"] < anim_state["total"]:
                self._analysis_anim_id = self.after(18, animate_step)
            else:
                self._analysis_anim_id = None

        self._analysis_anim_id = self.after(20, animate_step)

    def _load_csv_dataset(self):
        path = filedialog.askopenfilename(
            title="Select X-ray Intensity CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            df = pd.read_csv(path)
            self.detector.analyze(df)
            self.dataset_label = path.split("/")[-1]
            self.show_analysis()
        except Exception as exc:  # noqa: BLE001
            err_box = ctk.CTkToplevel(self)
            err_box.title("Invalid Dataset")
            err_box.geometry("420x160")
            err_box.configure(fg_color=SURFACE)
            ctk.CTkLabel(
                err_box,
                text=f"Could not load CSV:\n{exc}",
                font=sf_font(13),
                text_color=DANGER,
                wraplength=360,
            ).pack(expand=True, padx=SPACE_5, pady=SPACE_4)
            ctk.CTkButton(
                err_box,
                text="Close",
                corner_radius=RADIUS_PILL,
                fg_color=SURFACE_ALT,
                command=err_box.destroy,
            ).pack(pady=(0, SPACE_4))

    # --------------------------------------------------
    # DETECTION RESULTS
    # --------------------------------------------------

    def show_results(self):
        self.set_active_nav("results")
        self.clear_main()

        header = self.page_heading(
            "Detection Results",
            "Review flagged readings and statistical analysis results",
        )

        results = self.detector.analyze()
        summary = self.detector.get_summary()

        # Header actions: Filter segmented pill + Export CSV
        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.pack(side="right", anchor="n", pady=SPACE_1)

        filter_var = ctk.StringVar(value="All Readings")
        filter_seg = ctk.CTkSegmentedButton(
            controls,
            values=["All Readings", "Flagged Only"],
            variable=filter_var,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE,
            selected_color=SURFACE_HOVER,
            selected_hover_color=SURFACE_HOVER,
            unselected_color=SURFACE,
            unselected_hover_color=SURFACE_ALT,
            text_color=TEXT,
            font=sf_font(12, "bold"),
        )
        filter_seg.pack(side="left", padx=(0, SPACE_2))

        ctk.CTkButton(
            controls,
            text="Export CSV",
            height=34,
            width=104,
            corner_radius=RADIUS_PILL,
            fg_color=SURFACE,
            hover_color=SURFACE_HOVER,
            border_width=1,
            border_color=BORDER,
            text_color=TEXT,
            font=sf_font(12, "bold"),
            command=lambda: self._export_results_csv(results),
        ).pack(side="left")

        # Summary strip
        summary_strip = ctk.CTkFrame(
            self.main,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        summary_strip.pack(fill="x", pady=(0, SPACE_4))

        strip_items = [
            ("Total Readings", str(summary["total_readings"]), TEXT),
            ("Background", str(summary["background"]), ACCENT),
            ("Threshold", str(summary["threshold"]), WARNING),
            (
                "Flagged",
                str(summary["flagged_count"]),
                DANGER if summary["flagged_count"] > 0 else SUCCESS,
            ),
        ]

        summary_strip.grid_columnconfigure((0, 1, 2, 3), weight=1)
        for idx, (lbl, val, col) in enumerate(strip_items):
            cell = ctk.CTkFrame(summary_strip, fg_color="transparent")
            cell.grid(row=0, column=idx, sticky="w", padx=SPACE_5, pady=SPACE_4)
            ctk.CTkLabel(
                cell, text=lbl, font=sf_font(12), text_color=TEXT_SECONDARY
            ).pack(anchor="w")
            ctk.CTkLabel(
                cell, text=val, font=sf_font(20, "bold", mono=True), text_color=col
            ).pack(anchor="w", pady=(SPACE_1, 0))

        # Table container
        table_frame = ctk.CTkFrame(
            self.main,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        table_frame.pack(fill="both", expand=True)

        ctk.CTkLabel(
            table_frame,
            text="Intensity Readings",
            font=sf_font(16, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=SPACE_5, pady=(SPACE_4, SPACE_3))

        table_inner = ctk.CTkFrame(table_frame, fg_color="transparent")
        table_inner.pack(
            fill="both", expand=True, padx=SPACE_4, pady=(0, SPACE_4)
        )

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "SpaceX.Treeview",
            background=BG,
            foreground=TEXT,
            fieldbackground=BG,
            borderwidth=0,
            rowheight=36,
            font=sf_font(12, mono=True),
        )
        style.configure(
            "SpaceX.Treeview.Heading",
            background=SURFACE_ALT,
            foreground=TEXT_SECONDARY,
            borderwidth=0,
            relief="flat",
            font=sf_font(12, "bold"),
        )
        style.map(
            "SpaceX.Treeview",
            background=[("selected", SURFACE_ALT)],
            foreground=[("selected", TEXT)],
        )

        columns = ("time", "intensity", "threshold", "status")
        table = ttk.Treeview(
            table_inner,
            columns=columns,
            show="headings",
            style="SpaceX.Treeview",
        )

        table.heading("time", text="Sample")
        table.heading("intensity", text="Intensity")
        table.heading("threshold", text="Threshold")
        table.heading("status", text="Detection Status")

        table.column("time", width=110, anchor="center")
        table.column("intensity", width=140, anchor="center")
        table.column("threshold", width=140, anchor="center")
        table.column("status", width=220, anchor="center")

        table.tag_configure("normal", foreground=TEXT_SECONDARY)
        table.tag_configure("flagged", foreground=DANGER)

        scrollbar = ctk.CTkScrollbar(
            table_inner,
            orientation="vertical",
            command=table.yview,
            fg_color=SURFACE,
            button_color=SURFACE_ALT,
            button_hover_color=SURFACE_HOVER,
        )
        table.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y", padx=(SPACE_2, 0))
        table.pack(side="left", fill="both", expand=True)

        def populate_rows(mode: str):
            for item in table.get_children():
                table.delete(item)
            for _, row in results.iterrows():
                is_flagged = bool(row["Possible_Flare"])
                if mode == "Flagged Only" and not is_flagged:
                    continue
                status = "Possible Increase" if is_flagged else "Normal"
                table.insert(
                    "",
                    "end",
                    values=(
                        int(row["Time"]),
                        row["Intensity"],
                        summary["threshold"],
                        status,
                    ),
                    tags=("flagged" if is_flagged else "normal",),
                )

        filter_seg.configure(command=populate_rows)
        populate_rows("All Readings")

    def _export_results_csv(self, results: pd.DataFrame):
        path = filedialog.asksaveasfilename(
            title="Export Detection Results",
            defaultextension=".csv",
            initialfile="solar_flare_results.csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if path:
            results.to_csv(path, index=False)

    # --------------------------------------------------
    # LIVE MONITORING
    # --------------------------------------------------

    def show_live_monitor(self):
        self.set_active_nav("live")
        self.clear_main()
        LiveMonitor(self.main).pack(fill="both", expand=True)


if __name__ == "__main__":
    app = SolarFlareApp()
    app.mainloop()
