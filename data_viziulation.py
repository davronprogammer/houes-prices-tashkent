"""
╔══════════════════════════════════════════════════════════════╗
║         DATA PIPELINE — Vizualizatsiya bosqichi              ║
║         Loyiha: Toshkent uy ijarasi narxlari                 ║
║         Kirish:  transformed_data_ijara.csv                  ║
║         Chiqish: 4 ta vizualizatsiya (PNG)                   ║
╚══════════════════════════════════════════════════════════════╝

4 ta vizualizatsiya:
    1. Tuman bo'yicha o'rtacha narx (Horizontal Bar Chart)
    2. Yillik narx o'sishi 2020–2026 (Line Chart)
    3. Narx taqsimoti xona soni bo'yicha (Box Plot)
    4. Fasl va xona soni bo'yicha issiqlik xaritasi (Heatmap)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ──────────────────────────────────────────────
# SOZLAMALAR
# ──────────────────────────────────────────────
INPUT_CSV = "transformed_data_ijara.csv"

# Rang palitralari
COLORS_BLUE  = ["#1A3A5C", "#1F4E79", "#2874A6", "#3498DB", "#5DADE2",
                 "#85C1E9", "#AED6F1", "#D6EAF8", "#EBF5FB", "#F0F8FF",
                 "#B3CDE0", "#6497B1", "#005B96"]
COLORS_GREEN = ["#145A32", "#1E8449", "#27AE60", "#2ECC71", "#82E0AA"]
COLOR_ACCENT = "#F39C12"
COLOR_BG     = "#0D1117"
COLOR_CARD   = "#161B22"
COLOR_TEXT   = "#E6EDF3"
COLOR_GRID   = "#30363D"

def dark_style():
    """Barcha grafiklarga qo'llaniladigan dark tema."""
    plt.rcParams.update({
        "figure.facecolor":  COLOR_BG,
        "axes.facecolor":    COLOR_CARD,
        "axes.edgecolor":    COLOR_GRID,
        "axes.labelcolor":   COLOR_TEXT,
        "axes.titlecolor":   COLOR_TEXT,
        "xtick.color":       COLOR_TEXT,
        "ytick.color":       COLOR_TEXT,
        "text.color":        COLOR_TEXT,
        "grid.color":        COLOR_GRID,
        "grid.linewidth":    0.6,
        "font.family":       "DejaVu Sans",
        "font.size":         11,
        "axes.titlesize":    14,
        "axes.titleweight":  "bold",
    })

dark_style()


# ──────────────────────────────────────────────
# MA'LUMOTNI YUKLASH
# ──────────────────────────────────────────────
print("📂 Ma'lumot yuklanmoqda...")
df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig")
print(f"   ✅ {len(df):,} qator, {len(df.columns)} ustun\n")


# ══════════════════════════════════════════════
# VIZ 1: TUMAN BO'YICHA O'RTACHA NARX
#         Horizontal Gradient Bar Chart
# ══════════════════════════════════════════════
def viz1_district_prices():
    print("📊 Viz 1: Tuman bo'yicha o'rtacha narx...")

    dist_data = (
        df[df["district"] != "Unknown"]
        .groupby("district")["price_usd"]
        .agg(["mean", "median", "count"])
        .round(1)
        .sort_values("mean", ascending=True)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(13, 8))
    fig.patch.set_facecolor(COLOR_BG)
    ax.set_facecolor(COLOR_CARD)

    # Gradient ranglar
    n = len(dist_data)
    bar_colors = plt.cm.Blues(np.linspace(0.35, 0.95, n))

    bars = ax.barh(
        dist_data["district"],
        dist_data["mean"],
        color=bar_colors,
        height=0.65,
        zorder=3,
    )

    # Median nuqtalari
    ax.scatter(
        dist_data["median"],
        dist_data["district"],
        color=COLOR_ACCENT,
        zorder=5,
        s=60,
        marker="D",
        label="Median narx",
    )

    # Narx va elon soni yozuvlar
    for i, (_, row) in enumerate(dist_data.iterrows()):
        ax.text(
            row["mean"] + 5, i,
            f"  ${row['mean']:.0f}",
            va="center", ha="left",
            color=COLOR_TEXT, fontsize=10, fontweight="bold",
        )
        ax.text(
            8, i,
            f"({row['count']:.0f} ta)",
            va="center", ha="left",
            color="#8B949E", fontsize=9,
        )

    # O'rtacha chiziq
    overall_avg = df["price_usd"].mean()
    ax.axvline(overall_avg, color="#E74C3C", linewidth=1.8,
               linestyle="--", zorder=4, label=f"Umumiy o'rtacha: ${overall_avg:.0f}")

    ax.set_xlabel("O'rtacha ijara narxi (USD / oy)", fontsize=12, labelpad=10)
    ax.set_title(
        "Toshkent tumanlari bo'yicha uy ijarasi narxlari\n"
        "(O'rtacha va median, 2020–2026)",
        fontsize=15, fontweight="bold", pad=20,
    )
    ax.set_xlim(0, dist_data["mean"].max() * 1.22)
    ax.grid(axis="x", alpha=0.4, zorder=0)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(loc="lower right", facecolor=COLOR_CARD,
              edgecolor=COLOR_GRID, labelcolor=COLOR_TEXT, fontsize=10)

    # Watermark
    fig.text(0.99, 0.01, "Manba: OLX.uz | Data Pipeline Loyihasi",
             ha="right", va="bottom", color="#484F58", fontsize=8)

    plt.tight_layout()
    plt.savefig("viz1_district_prices.png", dpi=150,
                bbox_inches="tight", facecolor=COLOR_BG)
    plt.close()
    print("   ✅ viz1_district_prices.png saqlandi")


# ══════════════════════════════════════════════
# VIZ 2: YILLIK NARX O'SISHI 2020–2026
#         Multi-Line Chart (xona soni bo'yicha)
# ══════════════════════════════════════════════
def viz2_yearly_trend():
    print("📊 Viz 2: Yillik narx o'sishi...")

    yearly = (
        df.groupby(["year", "rooms"])["price_usd"]
        .mean()
        .round(1)
        .reset_index()
    )
    yearly_total = (
        df.groupby("year")["price_usd"]
        .mean()
        .round(1)
        .reset_index()
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7),
                                    gridspec_kw={"width_ratios": [3, 1]})
    fig.patch.set_facecolor(COLOR_BG)

    # ── Chap: Xona soni bo'yicha trend ──
    ax1.set_facecolor(COLOR_CARD)
    room_colors = {1: "#3498DB", 2: "#27AE60", 3: COLOR_ACCENT, 4: "#E74C3C"}
    room_labels = {1: "1 xona", 2: "2 xona", 3: "3 xona", 4: "4 xona"}

    for room, color in room_colors.items():
        room_data = yearly[yearly["rooms"] == room].sort_values("year")
        ax1.plot(
            room_data["year"], room_data["price_usd"],
            color=color, linewidth=2.5, marker="o",
            markersize=7, markerfacecolor=color,
            markeredgecolor=COLOR_BG, markeredgewidth=1.5,
            label=room_labels[room], zorder=4,
        )
        # Shading
        ax1.fill_between(
            room_data["year"], room_data["price_usd"],
            alpha=0.07, color=color,
        )
        # Oxirgi nuqta yozuvi
        last = room_data.iloc[-1]
        ax1.annotate(
            f"${last['price_usd']:.0f}",
            xy=(last["year"], last["price_usd"]),
            xytext=(6, 0), textcoords="offset points",
            color=color, fontsize=9, fontweight="bold",
            va="center",
        )

    # Umumiy trend (qalin)
    ax1.plot(
        yearly_total["year"], yearly_total["price_usd"],
        color="white", linewidth=3.5, linestyle="--",
        marker="s", markersize=8,
        markerfacecolor=COLOR_BG, markeredgecolor="white",
        label="Umumiy o'rtacha", zorder=5, alpha=0.85,
    )

    ax1.set_title(
        "Yillik Narx O'sishi — Xona Soni bo'yicha (2020–2026)",
        fontsize=14, fontweight="bold", pad=15,
    )
    ax1.set_xlabel("Yil", fontsize=12)
    ax1.set_ylabel("O'rtacha Narx (USD/oy)", fontsize=12)
    ax1.set_xticks(range(2020, 2027))
    ax1.grid(alpha=0.35, zorder=0)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(facecolor=COLOR_CARD, edgecolor=COLOR_GRID,
               labelcolor=COLOR_TEXT, fontsize=10, loc="upper left")

    # ── O'ng: O'sish foizi ──
    ax2.set_facecolor(COLOR_CARD)
    base = yearly_total.iloc[0]["price_usd"]
    growth = ((yearly_total["price_usd"] - base) / base * 100).round(1)

    bars = ax2.barh(
        yearly_total["year"].astype(str),
        growth,
        color=[COLORS_GREEN[min(i, 4)] for i in range(len(growth))],
        height=0.6,
    )
    for bar, val in zip(bars, growth):
        ax2.text(
            val + 0.5, bar.get_y() + bar.get_height() / 2,
            f"+{val:.1f}%", va="center",
            color=COLOR_TEXT, fontsize=10, fontweight="bold",
        )
    ax2.set_title("2020 bazisiga\nnisbatan o'sish", fontsize=12, fontweight="bold")
    ax2.set_xlabel("O'sish (%)")
    ax2.set_xlim(0, growth.max() * 1.3)
    ax2.grid(axis="x", alpha=0.3)
    ax2.spines[["top", "right", "left"]].set_visible(False)

    fig.text(0.99, 0.01, "Manba: OLX.uz | Data Pipeline Loyihasi",
             ha="right", va="bottom", color="#484F58", fontsize=8)

    plt.tight_layout()
    plt.savefig("viz2_yearly_trend.png", dpi=150,
                bbox_inches="tight", facecolor=COLOR_BG)
    plt.close()
    print("   ✅ viz2_yearly_trend.png saqlandi")


# ══════════════════════════════════════════════
# VIZ 3: NARX TAQSIMOTI — XONA SONI BO'YICHA
#         Box Plot + Violin + Swarm
# ══════════════════════════════════════════════
def viz3_price_distribution():
    print("📊 Viz 3: Narx taqsimoti (Box + Violin)...")

    fig, axes = plt.subplots(1, 2, figsize=(16, 8))
    fig.patch.set_facecolor(COLOR_BG)

    room_colors = {1: "#3498DB", 2: "#27AE60", 3: COLOR_ACCENT, 4: "#E74C3C"}
    palette     = {str(k): v for k, v in room_colors.items()}

    df_plot = df[df["rooms"].isin([1, 2, 3, 4])].copy()
    df_plot["rooms_str"] = df_plot["rooms"].astype(str) + " xona"
    room_order = ["1 xona", "2 xona", "3 xona", "4 xona"]
    pal = {"1 xona": "#3498DB", "2 xona": "#27AE60",
           "3 xona": COLOR_ACCENT, "4 xona": "#E74C3C"}

    # ── Violin plot ──
    ax1 = axes[0]
    ax1.set_facecolor(COLOR_CARD)
    sns.violinplot(
        data=df_plot, x="rooms_str", y="price_usd",
        palette=pal, order=room_order,
        inner="quartile", ax=ax1,
        linewidth=1.5, cut=0,
    )
    ax1.set_title("Narx Taqsimoti — Xona Soni bo'yicha\n(Violin Plot)", fontsize=14, fontweight="bold")
    ax1.set_xlabel("Xona soni", fontsize=12)
    ax1.set_ylabel("Narx (USD/oy)", fontsize=12)
    ax1.grid(axis="y", alpha=0.3)
    ax1.spines[["top", "right"]].set_visible(False)

    # Median yozuvlar
    for i, room in enumerate(room_order):
        med = df_plot[df_plot["rooms_str"] == room]["price_usd"].median()
        ax1.text(i, med + 15, f"${med:.0f}", ha="center",
                 color="white", fontsize=10, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#00000066", edgecolor="none"))

    # ── Box plot + Strip ──
    ax2 = axes[1]
    ax2.set_facecolor(COLOR_CARD)

    # Tuman + xona narxi — grouped box
    dist_room = (
        df_plot[df_plot["district"] != "Unknown"]
        .groupby(["district", "rooms"])["price_usd"]
        .mean()
        .round(0)
        .reset_index()
    )
    dist_pivot = dist_room.pivot(index="district", columns="rooms", values="price_usd")

    x      = np.arange(len(dist_pivot))
    width  = 0.2
    room_c = [("#3498DB", "1 xona"), ("#27AE60", "2 xona"),
              (COLOR_ACCENT, "3 xona"), ("#E74C3C", "4 xona")]

    for idx, (color, label) in enumerate(room_c):
        col = idx + 1
        if col in dist_pivot.columns:
            vals = dist_pivot[col].fillna(0)
            ax2.bar(x + idx * width, vals, width, label=label,
                    color=color, alpha=0.85, zorder=3)

    ax2.set_title("Tuman + Xona Soni — O'rtacha Narx\n(Grouped Bar Chart)", fontsize=14, fontweight="bold")
    ax2.set_xlabel("Tuman", fontsize=12)
    ax2.set_ylabel("O'rtacha Narx (USD/oy)", fontsize=12)
    ax2.set_xticks(x + width * 1.5)
    ax2.set_xticklabels(dist_pivot.index, rotation=40, ha="right", fontsize=9)
    ax2.grid(axis="y", alpha=0.3, zorder=0)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(facecolor=COLOR_CARD, edgecolor=COLOR_GRID,
               labelcolor=COLOR_TEXT, fontsize=10)

    fig.text(0.99, 0.01, "Manba: OLX.uz | Data Pipeline Loyihasi",
             ha="right", va="bottom", color="#484F58", fontsize=8)

    plt.tight_layout()
    plt.savefig("viz3_price_distribution.png", dpi=150,
                bbox_inches="tight", facecolor=COLOR_BG)
    plt.close()
    print("   ✅ viz3_price_distribution.png saqlandi")


# ══════════════════════════════════════════════
# VIZ 4: TO'LIQ DASHBOARD
#         6 ta kichik grafik bitta rasmda
# ══════════════════════════════════════════════
def viz4_dashboard():
    print("📊 Viz 4: To'liq Dashboard (6-panel)...")

    fig = plt.figure(figsize=(20, 14))
    fig.patch.set_facecolor(COLOR_BG)

    gs = GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.38)
    ax1 = fig.add_subplot(gs[0, :2])   # Fasl bo'yicha narx
    ax2 = fig.add_subplot(gs[0, 2])    # Narx kategoriyasi (Donut)
    ax3 = fig.add_subplot(gs[1, :])    # Heatmap
    ax4 = fig.add_subplot(gs[2, 0])    # Maydon vs Narx scatter
    ax5 = fig.add_subplot(gs[2, 1])    # Amenity score
    ax6 = fig.add_subplot(gs[2, 2])    # Qavat kategoriyasi

    for ax in [ax1, ax2, ax3, ax4, ax5, ax6]:
        ax.set_facecolor(COLOR_CARD)

    # ── Panel 1: Fasl bo'yicha o'rtacha narx ──
    season_order  = ["Winter", "Spring", "Summer", "Autumn"]
    season_colors = ["#5DADE2", "#27AE60", COLOR_ACCENT, "#E67E22"]
    season_data   = df.groupby("season")["price_usd"].mean().reindex(season_order)

    bars = ax1.bar(season_order, season_data, color=season_colors,
                   width=0.55, zorder=3, edgecolor=COLOR_BG, linewidth=1.5)
    for bar, val in zip(bars, season_data):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 4,
                 f"${val:.0f}", ha="center", va="bottom",
                 color=COLOR_TEXT, fontsize=12, fontweight="bold")
    ax1.set_title("Fasl bo'yicha O'rtacha Narx", fontsize=13, fontweight="bold")
    ax1.set_ylabel("USD/oy")
    ax1.set_ylim(0, season_data.max() * 1.18)
    ax1.grid(axis="y", alpha=0.3, zorder=0)
    ax1.spines[["top", "right"]].set_visible(False)

    # ── Panel 2: Narx kategoriyasi Donut ──
    cat_order  = ["Juda arzon", "Arzon", "O'rta", "Qimmat", "Juda qimmat"]
    cat_colors = ["#1ABC9C", "#3498DB", "#F39C12", "#E67E22", "#E74C3C"]
    cat_counts = df["price_category"].value_counts().reindex(cat_order).fillna(0)

    wedges, texts, autotexts = ax2.pie(
        cat_counts,
        labels=cat_order,
        colors=cat_colors,
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.75,
        wedgeprops=dict(width=0.55, edgecolor=COLOR_BG, linewidth=2),
    )
    for t in texts:
        t.set_color(COLOR_TEXT); t.set_fontsize(8)
    for at in autotexts:
        at.set_color("white"); at.set_fontsize(8); at.set_fontweight("bold")
    ax2.set_title("Narx Kategoriyalari", fontsize=13, fontweight="bold")

    # ── Panel 3: Heatmap — Tuman × Yil ──
    heat_data = (
        df[df["district"] != "Unknown"]
        .groupby(["district", "year"])["price_usd"]
        .mean()
        .round(0)
        .unstack("year")
        .fillna(0)
    )
    sns.heatmap(
        heat_data,
        ax=ax3,
        cmap="YlOrRd",
        annot=True,
        fmt=".0f",
        linewidths=0.5,
        linecolor=COLOR_BG,
        cbar_kws={"label": "O'rtacha narx (USD)"},
        annot_kws={"size": 9, "weight": "bold"},
    )
    ax3.set_title("Tuman × Yil — O'rtacha Ijara Narxi (Heatmap)", fontsize=13, fontweight="bold")
    ax3.set_xlabel("Yil", fontsize=11)
    ax3.set_ylabel("Tuman", fontsize=11)
    ax3.tick_params(axis="x", rotation=0)
    ax3.tick_params(axis="y", rotation=0)

    # ── Panel 4: Maydon vs Narx (Scatter) ──
    room_c = {1: "#3498DB", 2: "#27AE60", 3: COLOR_ACCENT, 4: "#E74C3C"}
    for room, color in room_c.items():
        mask = df["rooms"] == room
        ax4.scatter(
            df.loc[mask, "area_m2"],
            df.loc[mask, "price_usd"],
            color=color, alpha=0.4, s=12,
            label=f"{room} xona", zorder=3,
        )
    ax4.set_title("Maydon vs Narx", fontsize=13, fontweight="bold")
    ax4.set_xlabel("Maydon (m²)")
    ax4.set_ylabel("Narx (USD/oy)")
    ax4.grid(alpha=0.3, zorder=0)
    ax4.spines[["top", "right"]].set_visible(False)
    ax4.legend(fontsize=8, facecolor=COLOR_CARD,
               edgecolor=COLOR_GRID, labelcolor=COLOR_TEXT)

    # ── Panel 5: Amenity Score taqsimoti ──
    score_counts = df["amenity_score"].value_counts().sort_index()
    score_colors = plt.cm.RdYlGn(np.linspace(0.2, 0.9, len(score_counts)))
    bars5 = ax5.bar(score_counts.index, score_counts.values,
                    color=score_colors, zorder=3, edgecolor=COLOR_BG)
    for bar in bars5:
        ax5.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10,
                 str(int(bar.get_height())), ha="center", va="bottom",
                 color=COLOR_TEXT, fontsize=8)
    ax5.set_title("Qulaylik Balli (Amenity Score)", fontsize=13, fontweight="bold")
    ax5.set_xlabel("Ball (0–8)")
    ax5.set_ylabel("Elon soni")
    ax5.grid(axis="y", alpha=0.3, zorder=0)
    ax5.spines[["top", "right"]].set_visible(False)

    # ── Panel 6: Qavat kategoriyasi ──
    floor_order  = ["Ground", "Low", "Mid", "High", "Top"]
    floor_colors = ["#1ABC9C", "#3498DB", "#9B59B6", "#E67E22", "#E74C3C"]
    floor_counts = df["floor_category"].value_counts().reindex(floor_order).fillna(0)
    wedges6, _, autos6 = ax6.pie(
        floor_counts,
        labels=floor_order,
        colors=floor_colors,
        autopct="%1.0f%%",
        startangle=90,
        wedgeprops=dict(width=0.6, edgecolor=COLOR_BG, linewidth=2),
        pctdistance=0.75,
    )
    for t in wedges6:
        pass
    for at in autos6:
        at.set_color("white"); at.set_fontsize(9); at.set_fontweight("bold")
    ax6.set_title("Qavat Kategoriyasi", fontsize=13, fontweight="bold")

    # ── Sarlavha ──
    fig.suptitle(
        "Toshkent Uy Ijarasi — To'liq Ma'lumotlar Tahlili Dashboard\n"
        "OLX.uz  |  2020–2026  |  4,995 ta elon",
        fontsize=17, fontweight="bold",
        color=COLOR_TEXT, y=0.98,
    )
    fig.text(0.99, 0.005, "Data Pipeline Loyihasi — Vizualizatsiya bosqichi",
             ha="right", va="bottom", color="#484F58", fontsize=9)

    plt.savefig("viz4_dashboard.png", dpi=150,
                bbox_inches="tight", facecolor=COLOR_BG)
    plt.close()
    print("   ✅ viz4_dashboard.png saqlandi")


# ──────────────────────────────────────────────
# ISHGA TUSHIRISH
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("  VIZUALIZATSIYA BOSHLANDI")
    print("=" * 55)

    viz1_district_prices()
    viz2_yearly_trend()
    viz3_price_distribution()
    viz4_dashboard()

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║               VIZUALIZATSIYA YAKUNIY HISOBOT                 ║
╠══════════════════════════════════════════════════════════════╣
  4 ta grafik muvaffaqiyatli saqlandi:

  📊 viz1_district_prices.png
     → 12 ta tuman bo'yicha o'rtacha + median narx

  📈 viz2_yearly_trend.png
     → 2020–2026 yillik narx o'sishi (xona soni bo'yicha)

  🎻 viz3_price_distribution.png
     → Violin + Grouped Bar Chart

  🖥️  viz4_dashboard.png
     → 6-panelli to'liq dashboard:
        Fasl narxi | Donut | Heatmap
        Scatter    | Amenity | Qavat

╚══════════════════════════════════════════════════════════════╝
    """)