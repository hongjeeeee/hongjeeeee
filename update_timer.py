from datetime import date, datetime, timedelta, timezone
from pathlib import Path

# === 설정값 ===
START_DATE = date(2026, 12, 21)  # 공군 입대일
END_DATE = date(2028, 9, 20)     # 전역일 (21개월 기준)
OUTPUT_PATH = Path("military_timer.svg")

WEEKDAYS_KR = ["월", "화", "수", "목", "금", "토", "일"]
KST = timezone(timedelta(hours=9))
today = datetime.now(KST).date()

total_days = (END_DATE - START_DATE).days + 1  # 640일 (입대일·전역일 포함)
today_str = today.strftime("%Y.%m.%d")

if today < START_DATE:
    until_enlist = (START_DATE - today).days
    until_discharge = (END_DATE - today).days
    pct = 0.0
    hero_text = f"입대 D-{until_enlist}"
    badge_text = "입대 예정"
    badge_bg = "#1e3a5f"
    badge_fg = "#7dd3fc"
    sub_left = f"전역까지 {until_discharge}일 · 총 복무 {total_days}일 · {today_str} 기준"
    bar_start, bar_end = "#38bdf8", "#60a5fa"
elif today <= END_DATE:
    served_days = (today - START_DATE).days + 1
    remaining_days = (END_DATE - today).days
    pct = (served_days / total_days) * 100
    if remaining_days == 0:
        hero_text = "전역 D-Day"
        badge_text = "전역일!"
        badge_bg, badge_fg = "#064e3b", "#6ee7b7"
        sub_left = f"복무 {served_days}일 / {total_days}일 · 오늘 전역! · {today_str} 기준"
    else:
        hero_text = f"D-{remaining_days}"
        badge_text = "복무 중"
        badge_bg, badge_fg = "#0c4a6e", "#7dd3fc"
        sub_left = f"복무 {served_days}일 / {total_days}일 · 남은 {remaining_days}일 · {today_str} 기준"
    bar_start, bar_end = "#38bdf8", "#818cf8"
else:
    days_since = (today - END_DATE).days
    pct = 100.0
    hero_text = f"전역 D+{days_since}"
    badge_text = "전역 완료"
    badge_bg, badge_fg = "#064e3b", "#6ee7b7"
    sub_left = f"만기 전역 완료 · 총 {total_days}일 복무 · {today_str} 기준"
    bar_start, bar_end = "#34d399", "#38bdf8"

bar_max_width = 496
fill_width = 0 if pct == 0 else max(8, round(bar_max_width * (pct / 100.0), 1))
bar_rect = (
    f'<rect x="32" y="124" width="{fill_width}" height="12" rx="6" fill="url(#barGrad)" />'
    if fill_width > 0
    else ""
)

end_label = f"전역일 {END_DATE.strftime('%Y.%m.%d')} ({WEEKDAYS_KR[END_DATE.weekday()]})"
start_label = f"입대일 {START_DATE.strftime('%Y.%m.%d')} ({WEEKDAYS_KR[START_DATE.weekday()]}) · 21개월"

svg = f"""<svg width="560" height="190" viewBox="0 0 560 190" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b192c" />
      <stop offset="100%" stop-color="#112a4d" />
    </linearGradient>
    <linearGradient id="barGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{bar_start}" />
      <stop offset="100%" stop-color="{bar_end}" />
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="558" height="188" rx="16" fill="url(#bgGrad)" stroke="#1e3a5f" stroke-width="2" />

  <!-- 헤더 -->
  <path d="M32 32 L50 26 L44 41 L40 35 Z" fill="#38bdf8" />
  <text x="60" y="38" fill="#94a3b8" font-size="14" font-weight="600"
        font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif">
    ROKAF · 공군 전역일 타이머
  </text>

  <rect x="448" y="20" width="80" height="26" rx="13" fill="{badge_bg}" />
  <text x="488" y="37" fill="{badge_fg}" font-size="12" font-weight="600" text-anchor="middle"
        font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif">
    {badge_text}
  </text>

  <!-- 메인 D-Day & 날짜 -->
  <text x="32" y="96" fill="#f8fafc" font-size="40" font-weight="800"
        font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif">
    {hero_text}
  </text>

  <text x="528" y="76" fill="#e2e8f0" font-size="15" font-weight="700" text-anchor="end"
        font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif">
    {end_label}
  </text>
  <text x="528" y="97" fill="#94a3b8" font-size="12" text-anchor="end"
        font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif">
    {start_label}
  </text>

  <!-- 복무율 프로그레스 바 -->
  <rect x="32" y="124" width="{bar_max_width}" height="12" rx="6" fill="#1e293b" />
  {bar_rect}

  <!-- 하단 정보 -->
  <text x="32" y="162" fill="#cbd5e1" font-size="12"
        font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif">
    {sub_left}
  </text>
  <text x="528" y="162" fill="#38bdf8" font-size="13" font-weight="700" text-anchor="end"
        font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif">
    {pct:.2f}%
  </text>
</svg>
"""

OUTPUT_PATH.write_text(svg.strip() + "\n", encoding="utf-8")
