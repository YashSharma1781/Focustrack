
import customtkinter as ctk
import matplotlib.pyplot as plt
import numpy as np
import json
import csv
import time

from pathlib import Path
from datetime import datetime, timedelta
from tkinter import ttk, messagebox, filedialog
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ==================== THEME ====================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG = "#090D12"
PANEL = "#10151D"
BORDER = "#202832"
TEXT = "#E5E7EB"
MUTED = "#8793A3"

PURPLE = "#A855F7"
CYAN = "#22D3EE"
PINK = "#EC4899"
BLUE = "#3B82F6"
GREEN = "#22C55E"

DATA_FILE = Path.home() / ".focustrack_sessions.json"


# ==================== APPLICATION ====================

class FocusTrack(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("FocusTrack | Productivity Studio")
        self.geometry("1280x850")
        self.minsize(1000, 700)
        self.configure(fg_color=BG)

        self.sessions = self.load_sessions()

        self.running = False
        self.remaining = 25 * 60
        self.elapsed = 0
        self.deadline = None
        self.active_task = ""
        self.active_duration = 0

        self.figures = []

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_dashboard()

        self.refresh_dashboard()
        self.update_timer()

    # ==================== DATA STORAGE ====================

    def load_sessions(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            return data if isinstance(data, list) else []

        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

    def save_sessions(self):
        try:
            temporary = DATA_FILE.with_suffix(".tmp")

            with open(temporary, "w", encoding="utf-8") as file:
                json.dump(self.sessions, file, indent=4)

            temporary.replace(DATA_FILE)
            return True

        except OSError as error:
            messagebox.showerror("Storage Error", str(error))
            return False

    # ==================== SIDEBAR ====================

    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=185,
            corner_radius=0,
            fg_color="#0B1017",
            border_width=1,
            border_color=BORDER
        )

        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="◈ FocusTrack",
            font=("Segoe UI", 23, "bold"),
            text_color=TEXT
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            sidebar,
            text="PRODUCTIVITY STUDIO",
            font=("Segoe UI", 10),
            text_color=MUTED
        ).pack(pady=(0, 35))

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Focus Session", self.focus_input),
            ("Session History", self.show_history),
            ("Export Report", self.export_report)
        ]

        for name, command in buttons:

            ctk.CTkButton(
                sidebar,
                text=name,
                command=command,
                anchor="w",
                height=42,
                corner_radius=6,
                fg_color="transparent",
                hover_color="#1C2533",
                text_color=TEXT,
                font=("Segoe UI", 13)
            ).pack(fill="x", padx=12, pady=5)

        ctk.CTkLabel(
            sidebar,
            text="FOCUSTRACK v2.0\nPersonal Workspace",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(side="bottom", pady=25)

    # ==================== DASHBOARD ====================

    def create_dashboard(self):

        self.main = ctk.CTkScrollableFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )

        self.main.grid(
            row=0, column=1,
            sticky="nsew",
            padx=16, pady=12
        )

        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )
        header.pack(fill="x", pady=(5, 18))

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=("Segoe UI", 28, "bold"),
            text_color=TEXT
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text=datetime.now().strftime("%A, %d %B %Y"),
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(side="right")

        self.create_stat_cards()
        self.create_focus_panel()
        self.create_chart_section()
        self.create_history_section()

    # ==================== STATISTIC CARDS ====================

    def create_stat_cards(self):

        container = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        container.pack(fill="x", pady=(0, 15))

        self.stat_labels = []

        cards = [
            ("TODAY'S FOCUS", "0 min", CYAN),
            ("TOTAL SESSIONS", "0", PURPLE),
            ("WEEKLY FOCUS", "0 min", PINK),
            ("DAILY GOAL", "0%", GREEN)
        ]

        for index, (title, value, color) in enumerate(cards):

            container.grid_columnconfigure(index, weight=1)

            card = ctk.CTkFrame(
                container,
                fg_color=PANEL,
                border_width=1,
                border_color=BORDER,
                corner_radius=8,
                height=100
            )

            card.grid(
                row=0, column=index,
                sticky="nsew",
                padx=5
            )

            card.grid_propagate(False)
            card.grid_columnconfigure(1, weight=1)

            indicator = ctk.CTkFrame(
                card,
                width=4,
                height=48,
                fg_color=color,
                corner_radius=4
            )

            indicator.grid(
                row=0, column=0,
                rowspan=2,
                padx=14, pady=20
            )

            ctk.CTkLabel(
                card,
                text=title,
                text_color=MUTED,
                font=("Segoe UI", 10, "bold")
            ).grid(row=0, column=1, sticky="sw", pady=(18, 0))

            label = ctk.CTkLabel(
                card,
                text=value,
                font=("Segoe UI", 25, "bold"),
                text_color=TEXT
            )

            label.grid(row=1, column=1, sticky="nw")

            self.stat_labels.append(label)

    # ==================== FOCUS TIMER ====================

    def create_focus_panel(self):

        panel = ctk.CTkFrame(
            self.main,
            fg_color=PANEL,
            border_width=1,
            border_color=BORDER,
            corner_radius=8
        )

        panel.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            panel,
            text="Focus Session",
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 5))

        controls = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        controls.pack(fill="x", padx=20, pady=10)

        self.task_entry = ctk.CTkEntry(
            controls,
            placeholder_text="What are you working on?",
            height=38,
            fg_color=BG,
            border_color=BORDER
        )

        self.task_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 12)
        )

        self.duration_entry = ctk.CTkEntry(
            controls,
            width=90,
            height=38,
            fg_color=BG,
            border_color=BORDER
        )

        self.duration_entry.insert(0, "25")
        self.duration_entry.pack(side="left")

        ctk.CTkLabel(
            controls,
            text=" min",
            text_color=MUTED
        ).pack(side="left")

        self.timer_label = ctk.CTkLabel(
            panel,
            text="25:00",
            font=("Consolas", 58, "bold"),
            text_color=CYAN
        )

        self.timer_label.pack(pady=(8, 0))

        self.status_label = ctk.CTkLabel(
            panel,
            text="Ready to focus",
            text_color=MUTED,
            font=("Segoe UI", 12)
        )

        self.status_label.pack()

        self.progress = ctk.CTkProgressBar(
            panel,
            height=5,
            progress_color=CYAN,
            fg_color=BORDER
        )

        self.progress.pack(fill="x", padx=80, pady=15)
        self.progress.set(0)

        button_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        button_frame.pack(pady=(0, 18))

        self.start_button = ctk.CTkButton(
            button_frame,
            text="Start Focus",
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.start_timer
        )

        self.start_button.pack(side="left", padx=5)

        ctk.CTkButton(
            button_frame,
            text="Pause",
            fg_color="#263142",
            hover_color="#354358",
            command=self.pause_timer
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            button_frame,
            text="Finish",
            fg_color="#263142",
            hover_color="#354358",
            command=self.finish_session
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            button_frame,
            text="Reset",
            fg_color="transparent",
            border_width=1,
            border_color=BORDER,
            hover_color="#263142",
            command=self.reset_timer
        ).pack(side="left", padx=5)

    # ==================== TIMER LOGIC ====================

    def start_timer(self):

        if self.running:
            return

        if not self.active_duration:

            task = self.task_entry.get().strip()

            if not task:
                messagebox.showwarning(
                    "Missing Task",
                    "Please enter a task name."
                )
                return

            try:
                minutes = int(self.duration_entry.get())

                if not 1 <= minutes <= 180:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Invalid Duration",
                    "Enter a duration between 1 and 180 minutes."
                )
                return

            self.active_task = task
            self.active_duration = minutes * 60
            self.remaining = self.active_duration
            self.elapsed = 0

            self.task_entry.configure(state="disabled")
            self.duration_entry.configure(state="disabled")

        self.deadline = time.monotonic() + self.remaining
        self.running = True

        self.status_label.configure(
            text="Focus session in progress",
            text_color=GREEN
        )

        self.start_button.configure(text="Running")

    def pause_timer(self):

        if not self.running:
            return

        self.sync_timer()
        self.running = False

        self.status_label.configure(
            text="Session paused",
            text_color=MUTED
        )

        self.start_button.configure(text="Resume")

    def sync_timer(self):

        if self.running:
            self.remaining = max(
                0,
                self.deadline - time.monotonic()
            )

            self.elapsed = (
                self.active_duration - self.remaining
            )

    def update_timer(self):

        self.sync_timer()

        seconds = int(np.ceil(self.remaining))
        minutes, seconds = divmod(seconds, 60)

        self.timer_label.configure(
            text=f"{minutes:02d}:{seconds:02d}"
        )

        if self.active_duration:
            self.progress.set(
                min(1, self.elapsed / self.active_duration)
            )

        if self.running and self.remaining <= 0:
            self.finish_session(completed=True)

        self.after(200, self.update_timer)

    def finish_session(self, completed=False):

        if not self.active_duration:
            return

        self.sync_timer()
        self.running = False

        if self.elapsed < 1:
            self.reset_timer()
            return

        session = {
            "task": self.active_task,
            "seconds": int(self.elapsed),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.now().strftime("%H:%M:%S"),
            "completed": completed
        }

        self.sessions.append(session)

        if not self.save_sessions():
            self.sessions.pop()
            self.start_button.configure(text="Resume")
            return

        self.reset_timer()
        self.refresh_dashboard()

        messagebox.showinfo(
            "Session Saved",
            "Your focus session has been recorded."
        )

    def reset_timer(self):

        self.running = False
        self.active_duration = 0
        self.active_task = ""
        self.elapsed = 0

        try:
            minutes = int(self.duration_entry.get())
            self.remaining = max(1, min(180, minutes)) * 60

        except ValueError:
            self.remaining = 25 * 60

        self.task_entry.configure(state="normal")
        self.duration_entry.configure(state="normal")

        self.progress.set(0)

        self.start_button.configure(text="Start Focus")

        self.status_label.configure(
            text="Ready to focus",
            text_color=MUTED
        )

    # ==================== ANALYTICS CHARTS ====================

    def create_chart_section(self):

        self.chart_container = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.chart_container.pack(fill="x", pady=(0, 15))

        self.chart_container.grid_columnconfigure(0, weight=3)
        self.chart_container.grid_columnconfigure(1, weight=2)

    def create_chart(self, title, row, column):

        panel = ctk.CTkFrame(
            self.chart_container,
            fg_color=PANEL,
            border_width=1,
            border_color=BORDER,
            corner_radius=8
        )

        panel.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=5, pady=5
        )

        ctk.CTkLabel(
            panel,
            text=title,
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(12, 0))

        fig, ax = plt.subplots(
            figsize=(5, 2.4),
            dpi=100
        )

        fig.patch.set_facecolor(PANEL)
        ax.set_facecolor(PANEL)

        ax.tick_params(
            colors=MUTED,
            labelsize=8,
            length=0
        )

        for spine in ax.spines.values():
            spine.set_visible(False)

        ax.grid(
            axis="y",
            color=BORDER,
            alpha=0.8,
            linewidth=0.6
        )

        ax.set_axisbelow(True)

        self.figures.append(fig)

        return panel, fig, ax

    def embed_chart(self, panel, fig):

        fig.tight_layout(pad=1.8)

        canvas = FigureCanvasTkAgg(
            fig,
            master=panel
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=8, pady=8
        )

    def gradient_area(self, ax, x, y, color):

        x = np.array(x, dtype=float)
        y = np.array(y, dtype=float)

        ax.plot(
            x, y,
            color=color,
            linewidth=1.8
        )

        # Multiple translucent layers create
        # the gradient-style area chart.

        for level in range(30):

            lower = y * (level / 30)
            upper = y * ((level + 1) / 30)

            ax.fill_between(
                x,
                lower,
                upper,
                color=color,
                alpha=0.025 + level * 0.012
            )

        ax.set_ylim(
            0,
            max(10, max(y) * 1.2)
        )

    def refresh_charts(self):

        for figure in self.figures:
            plt.close(figure)

        self.figures.clear()

        for widget in self.chart_container.winfo_children():
            widget.destroy()

        today = datetime.now().date()

        dates = [
            today - timedelta(days=i)
            for i in range(6, -1, -1)
        ]

        labels = [
            date.strftime("%a")
            for date in dates
        ]

        daily_minutes = []

        for date in dates:

            total = sum(
                session["seconds"]
                for session in self.sessions
                if session["date"] == date.isoformat()
            )

            daily_minutes.append(total / 60)

        # Chart 1: Weekly focus area graph

        panel, fig, ax = self.create_chart(
            "Weekly Focus Activity", 0, 0
        )

        self.gradient_area(
            ax,
            range(7),
            daily_minutes,
            PINK
        )

        ax.set_xticks(range(7))
        ax.set_xticklabels(labels)
        ax.set_ylabel("Minutes", color=MUTED, fontsize=8)

        self.embed_chart(panel, fig)

        # Chart 2: Focus by task

        tasks = {}

        for session in self.sessions:

            name = session["task"]

            tasks[name] = (
                tasks.get(name, 0)
                + session["seconds"] / 60
            )

        top_tasks = sorted(
            tasks.items(),
            key=lambda item: item[1],
            reverse=True
        )[:5]

        panel, fig, ax = self.create_chart(
            "Focus by Task", 0, 1
        )

        if top_tasks:

            names = [
                name[:12]
                for name, value in top_tasks
            ]

            values = [
                value
                for name, value in top_tasks
            ]

            ax.bar(
                names,
                values,
                color=PURPLE,
                width=0.5,
                alpha=0.85
            )

            ax.tick_params(axis="x", rotation=20)

        else:
            ax.text(
                0.5, 0.5,
                "No sessions recorded",
                transform=ax.transAxes,
                ha="center",
                color=MUTED
            )

            ax.set_xticks([])
            ax.set_yticks([])

        self.embed_chart(panel, fig)

        # Chart 3: Cumulative weekly focus

        panel, fig, ax = self.create_chart(
            "Cumulative Weekly Focus", 1, 0
        )

        cumulative = np.cumsum(daily_minutes)

        self.gradient_area(
            ax,
            range(7),
            cumulative,
            CYAN
        )

        ax.set_xticks(range(7))
        ax.set_xticklabels(labels)

        self.embed_chart(panel, fig)

        # Chart 4: Daily goal

        panel, fig, ax = self.create_chart(
            "Daily Goal Progress", 1, 1
        )

        goal = 120
        focused = daily_minutes[-1]

        achieved = min(focused, goal)
        remaining = max(0, goal - achieved)

        ax.pie(
            [achieved, remaining],
            colors=[BLUE, BORDER],
            startangle=90,
            counterclock=False,
            wedgeprops={"width": 0.18}
        )

        percentage = int(focused / goal * 100)

        ax.text(
            0, 0.05,
            f"{percentage}%",
            ha="center",
            va="center",
            fontsize=23,
            fontweight="bold",
            color=TEXT
        )

        ax.text(
            0, -0.22,
            "Daily target",
            ha="center",
            fontsize=9,
            color=MUTED
        )

        self.embed_chart(panel, fig)

    # ==================== SESSION HISTORY ====================

    def create_history_section(self):

        self.history_panel = ctk.CTkFrame(
            self.main,
            fg_color=PANEL,
            border_width=1,
            border_color=BORDER,
            corner_radius=8
        )

        self.history_panel.pack(fill="x", pady=(0, 15))

        header = ctk.CTkFrame(
            self.history_panel,
            fg_color="transparent"
        )

        header.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(
            header,
            text="Session History",
            font=("Segoe UI", 17, "bold")
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Export CSV",
            width=100,
            fg_color="#263142",
            command=self.export_report
        ).pack(side="right")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL,
            fieldbackground=PANEL,
            foreground=TEXT,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 11)
        )

        style.configure(
            "Treeview.Heading",
            background="#19212C",
            foreground=MUTED,
            relief="flat",
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "Treeview",
            background=[("selected", "#263B58")]
        )

        self.history = ttk.Treeview(
            self.history_panel,
            columns=("task", "date", "duration", "status"),
            show="headings",
            height=6
        )

        headings = [
            ("task", "TASK", 240),
            ("date", "DATE", 120),
            ("duration", "FOCUS TIME", 120),
            ("status", "STATUS", 120)
        ]

        for column, title, width in headings:

            self.history.heading(column, text=title)

            self.history.column(
                column,
                width=width,
                anchor="center"
            )

        self.history.pack(
            fill="x",
            padx=15,
            pady=(0, 15)
        )

    # ==================== REFRESH DASHBOARD ====================

    def refresh_dashboard(self):

        today = datetime.now().date()
        week_start = today - timedelta(days=6)

        today_seconds = sum(
            session["seconds"]
            for session in self.sessions
            if session["date"] == today.isoformat()
        )

        weekly_seconds = sum(
            session["seconds"]
            for session in self.sessions
            if week_start.isoformat()
            <= session["date"]
            <= today.isoformat()
        )

        today_minutes = today_seconds / 60
        weekly_minutes = weekly_seconds / 60

        values = [
            f"{today_minutes:.1f} min",
            str(len(self.sessions)),
            f"{weekly_minutes:.1f} min",
            f"{int(today_minutes / 120 * 100)}%"
        ]

        for label, value in zip(self.stat_labels, values):
            label.configure(text=value)

        for item in self.history.get_children():
            self.history.delete(item)

        for session in reversed(self.sessions):

            minutes, seconds = divmod(
                session["seconds"], 60
            )

            self.history.insert(
                "",
                "end",
                values=(
                    session["task"],
                    session["date"],
                    f"{minutes}m {seconds}s",
                    "Completed"
                    if session.get("completed")
                    else "Finished"
                )
            )

        self.refresh_charts()

    # ==================== NAVIGATION ====================

    def show_dashboard(self):
        self.main._parent_canvas.yview_moveto(0)

    def focus_input(self):
        self.show_dashboard()
        self.task_entry.focus_set()

    def show_history(self):
        self.main._parent_canvas.yview_moveto(1)

    # ==================== EXPORT REPORT ====================

    def export_report(self):

        if not self.sessions:
            messagebox.showinfo(
                "No Data",
                "Complete a focus session first."
            )
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="FocusTrack_Report.csv"
        )

        if not filename:
            return

        try:
            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Task",
                    "Date",
                    "Time",
                    "Duration (Seconds)",
                    "Completed"
                ])

                for session in self.sessions:

                    writer.writerow([
                        session["task"],
                        session["date"],
                        session["time"],
                        session["seconds"],
                        session.get("completed", False)
                    ])

            messagebox.showinfo(
                "Export Successful",
                "Your productivity report has been exported."
            )

        except OSError as error:
            messagebox.showerror("Export Error", str(error))


# ==================== MAIN ====================

if __name__ == "__main__":
    app = FocusTrack()
    app.mainloop()
