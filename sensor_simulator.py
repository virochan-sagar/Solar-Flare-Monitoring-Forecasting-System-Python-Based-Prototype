"""Simulated BH1750 visible-light sensor control & telemetry panel."""

import random

import customtkinter as ctk

from theme import (
    ACCENT,
    ACCENT_HOVER,
    ACCENT_SOFT,
    BORDER,
    DANGER,
    RADIUS_CARD,
    RADIUS_PILL,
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
    TEXT,
    TEXT_SECONDARY,
    WARNING,
    sf_font,
)


class SensorSimulator(ctk.CTkScrollableFrame):
    """Interactive BH1750 sensor simulator with presets and threshold controls."""

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="transparent",
            scrollbar_button_color=SURFACE_ALT,
            scrollbar_button_hover_color=SURFACE_HOVER,
        )
        self.pack(fill="both", expand=True)

        self.current_lux = 12450
        self.threshold = 20000
        self.auto_mode = True
        self.sim_after_id = None

        self.create_interface()
        self.update_display()
        self.start_simulation()

    def create_interface(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(SPACE_2, SPACE_5))

        title_col = ctk.CTkFrame(header, fg_color="transparent")
        title_col.pack(side="left")

        ctk.CTkLabel(
            title_col,
            text="Sensor Simulation",
            font=sf_font(28, "bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_col,
            text="BH1750 visible-light sensor • Simulated telemetry",
            font=sf_font(13),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", pady=(SPACE_1, 0))

        # Auto-simulation toggle pill
        self.auto_switch = ctk.CTkSwitch(
            header,
            text="Auto-Simulation",
            font=sf_font(13, "bold"),
            text_color=TEXT,
            progress_color=SUCCESS,
            button_color=TEXT,
            command=self.toggle_auto_mode,
        )
        self.auto_switch.select()
        self.auto_switch.pack(side="right", anchor="n", pady=SPACE_2)

        # Primary reading card
        self.reading_card = ctk.CTkFrame(
            self,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        self.reading_card.pack(fill="x", pady=(0, SPACE_4))

        top_row = ctk.CTkFrame(self.reading_card, fg_color="transparent")
        top_row.pack(fill="x", padx=SPACE_6, pady=(SPACE_5, SPACE_2))

        ctk.CTkLabel(
            top_row,
            text="Light Intensity",
            font=sf_font(13),
            text_color=TEXT_SECONDARY,
        ).pack(side="left")

        self.mode_pill = ctk.CTkLabel(
            top_row,
            text="Auto",
            font=sf_font(12, "bold"),
            text_color=ACCENT,
            fg_color=ACCENT_SOFT,
            corner_radius=RADIUS_PILL,
            padx=SPACE_3,
            pady=SPACE_1,
        )
        self.mode_pill.pack(side="right")

        val_row = ctk.CTkFrame(self.reading_card, fg_color="transparent")
        val_row.pack(fill="x", padx=SPACE_6, pady=(0, SPACE_3))

        self.lux_label = ctk.CTkLabel(
            val_row,
            text="12,450",
            font=sf_font(42, "bold", mono=True),
            text_color=TEXT,
        )
        self.lux_label.pack(side="left")

        ctk.CTkLabel(
            val_row,
            text="lux",
            font=sf_font(16),
            text_color=TEXT_SECONDARY,
        ).pack(side="left", padx=(SPACE_2, 0), pady=(SPACE_3, 0))

        self.intensity_bar = ctk.CTkProgressBar(
            self.reading_card,
            height=8,
            corner_radius=4,
            fg_color=SURFACE_ALT,
            progress_color=ACCENT,
        )
        self.intensity_bar.pack(fill="x", padx=SPACE_6, pady=(0, SPACE_5))

        # Status indicators row
        status_row = ctk.CTkFrame(self, fg_color="transparent")
        status_row.pack(fill="x", pady=(0, SPACE_4))
        status_row.grid_columnconfigure((0, 1), weight=1)

        self.status_card = ctk.CTkFrame(
            status_row,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        self.status_card.grid(row=0, column=0, padx=(0, SPACE_2), sticky="nsew")

        ctk.CTkLabel(
            self.status_card,
            text="Light Level",
            text_color=TEXT_SECONDARY,
            font=sf_font(12),
        ).pack(anchor="w", padx=SPACE_5, pady=(SPACE_4, SPACE_1))

        self.status_label = ctk.CTkLabel(
            self.status_card,
            text="Normal",
            text_color=SUCCESS,
            font=sf_font(22, "bold"),
        )
        self.status_label.pack(anchor="w", padx=SPACE_5, pady=(0, SPACE_4))

        self.led_card = ctk.CTkFrame(
            status_row,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        self.led_card.grid(row=0, column=1, padx=(SPACE_2, 0), sticky="nsew")

        ctk.CTkLabel(
            self.led_card,
            text="Virtual LED",
            text_color=TEXT_SECONDARY,
            font=sf_font(12),
        ).pack(anchor="w", padx=SPACE_5, pady=(SPACE_4, SPACE_1))

        self.led_label = ctk.CTkLabel(
            self.led_card,
            text="Off",
            text_color=SUCCESS,
            font=sf_font(22, "bold"),
        )
        self.led_label.pack(anchor="w", padx=SPACE_5, pady=(0, SPACE_4))

        # Sensor controls card
        controls = ctk.CTkFrame(
            self,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        controls.pack(fill="x", pady=(0, SPACE_4))

        ctrl_head = ctk.CTkFrame(controls, fg_color="transparent")
        ctrl_head.pack(fill="x", padx=SPACE_5, pady=(SPACE_4, SPACE_2))

        ctk.CTkLabel(
            ctrl_head,
            text="Manual Intensity Control",
            font=sf_font(16, "bold"),
            text_color=TEXT,
        ).pack(side="left")

        self.slider_value = ctk.CTkLabel(
            ctrl_head,
            text="12,450 lux",
            text_color=ACCENT,
            font=sf_font(14, "bold", mono=True),
        )
        self.slider_value.pack(side="right")

        self.slider = ctk.CTkSlider(
            controls,
            from_=0,
            to=65535,
            command=self.change_intensity,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
        )
        self.slider.set(self.current_lux)
        self.slider.pack(fill="x", padx=SPACE_5, pady=(SPACE_2, SPACE_4))

        ctk.CTkLabel(
            controls,
            text="Environment Presets",
            font=sf_font(12),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=SPACE_5, pady=(0, SPACE_2))

        preset_row = ctk.CTkFrame(controls, fg_color="transparent")
        preset_row.pack(fill="x", padx=SPACE_4, pady=(0, SPACE_5))

        presets = [
            ("Dark", 100),
            ("Room Lighting", 12000),
            ("Bright Sunlight", 50000),
        ]

        for name, value in presets:
            ctk.CTkButton(
                preset_row,
                text=name,
                command=lambda v=value: self.set_preset(v),
                fg_color=SURFACE_ALT,
                hover_color=SURFACE_HOVER,
                border_width=1,
                border_color=BORDER,
                text_color=TEXT,
                font=sf_font(13, "bold"),
                corner_radius=RADIUS_PILL,
                height=40,
            ).pack(side="left", expand=True, fill="x", padx=SPACE_1)

        # Threshold control card
        threshold_frame = ctk.CTkFrame(
            self,
            fg_color=SURFACE,
            corner_radius=RADIUS_CARD,
            border_width=1,
            border_color=BORDER,
        )
        threshold_frame.pack(fill="x", pady=(0, SPACE_2))

        thresh_head = ctk.CTkFrame(threshold_frame, fg_color="transparent")
        thresh_head.pack(fill="x", padx=SPACE_5, pady=(SPACE_4, SPACE_2))

        ctk.CTkLabel(
            thresh_head,
            text="Detection Threshold",
            font=sf_font(16, "bold"),
            text_color=TEXT,
        ).pack(side="left")

        self.threshold_label = ctk.CTkLabel(
            thresh_head,
            text="20,000 lux",
            text_color=WARNING,
            font=sf_font(14, "bold", mono=True),
        )
        self.threshold_label.pack(side="right")

        self.threshold_slider = ctk.CTkSlider(
            threshold_frame,
            from_=1000,
            to=60000,
            command=self.change_threshold,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
        )
        self.threshold_slider.set(self.threshold)
        self.threshold_slider.pack(fill="x", padx=SPACE_5, pady=(SPACE_2, SPACE_5))

    # --------------------------------------------------
    # SENSOR LOGIC
    # --------------------------------------------------

    def toggle_auto_mode(self):
        self.auto_mode = bool(self.auto_switch.get())
        self.update_display()

    def change_intensity(self, value):
        self.auto_mode = False
        self.auto_switch.deselect()
        self.current_lux = int(value)
        self.update_display()

    def set_preset(self, value):
        self.auto_mode = False
        self.auto_switch.deselect()
        self.current_lux = value
        self.slider.set(value)
        self.update_display()

    def change_threshold(self, value):
        self.threshold = int(value)
        self.threshold_label.configure(text=f"{self.threshold:,} lux")
        self.update_display()

    def update_display(self):
        lux = self.current_lux

        self.lux_label.configure(text=f"{lux:,}")
        self.slider_value.configure(text=f"{lux:,} lux")
        self.intensity_bar.set(min(1.0, max(0.0, lux / 65535.0)))

        if self.auto_mode:
            self.mode_pill.configure(
                text="Auto", text_color=ACCENT, fg_color=ACCENT_SOFT
            )
        else:
            self.mode_pill.configure(
                text="Manual", text_color=TEXT_SECONDARY, fg_color=SURFACE_ALT
            )

        if lux >= self.threshold:
            self.lux_label.configure(text_color=DANGER)
            self.intensity_bar.configure(progress_color=DANGER)
            self.status_label.configure(text="High (Above Threshold)", text_color=DANGER)
            self.status_card.configure(fg_color=SURFACE, border_color=BORDER)
            self.led_label.configure(text="On (Alert)", text_color=DANGER)
            self.led_card.configure(fg_color=SURFACE, border_color=BORDER)
        else:
            self.lux_label.configure(text_color=TEXT)
            self.intensity_bar.configure(progress_color=ACCENT)
            self.status_label.configure(text="Normal", text_color=SUCCESS)
            self.status_card.configure(fg_color=SURFACE, border_color=BORDER)
            self.led_label.configure(text="Off", text_color=SUCCESS)
            self.led_card.configure(fg_color=SURFACE, border_color=BORDER)

    def start_simulation(self):
        if self.auto_mode:
            self.current_lux += random.randint(-120, 120)
            self.current_lux = max(0, min(65535, self.current_lux))
            self.slider.set(self.current_lux)
            self.update_display()

        self.sim_after_id = self.after(1000, self.start_simulation)

    def destroy(self):
        if self.sim_after_id is not None:
            self.after_cancel(self.sim_after_id)
            self.sim_after_id = None
        super().destroy()
