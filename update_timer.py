from datetime import datetime, timedelta, timezone
from pathlib import Path

# === 설정값 ===
KST = timezone(timedelta(hours=9))
# 입영/전역 시각을 정확히 맞추려면 시/분을 수정하세요. (예: 14, 0, 0)
START_DT = datetime(2026, 12, 21, 0, 0, 0, tzinfo=KST)  # 공군 입대일
END_DT = datetime(2028, 9, 20, 0, 0, 0, tzinfo=KST)     # 전역일 (21개월 기준)
OUTPUT_PATH = Path("military_timer.svg")

# === 현재 시각 및 상태 계산 ===
now = datetime.now(KST)
today = now.date()
start_date = START_DT.date()
end_date = END_DT.date()
total_days = (end_date - start_date).days + 1  # 640일 (입대일·전역일 포함)

animate = True
if now < START_DT:
    total_sec = int((START_DT - now).total_seconds())
    until_enlist = (start_date - today).days
    until_discharge = (end_date - today).days
    top_text = f"입대 전 · 총 복무 {total_days}일"
    bottom_text = f"입대까지 {until_enlist}일 · 전역까지 {until_discharge}일"
elif now < END_DT:
    total_sec = int((END_DT - now).total_seconds())
    served_days = (today - start_date).days + 1
    remaining_days = (end_date - today).days
    pct = min(100.0, (served_days / total_days) * 100)
    top_text = f"{remaining_days}일 남음"
    bottom_text = f"복무 {served_days}일 / {total_days}일 · {pct:.2f}%"
else:
    total_sec = 0
    animate = False
    days_since = (today - end_date).days
    top_text = "전역 완료"
    if days_since == 0:
        bottom_text = f"오늘 전역! · 총 복무 {total_days}일"
    else:
        bottom_text = f"전역 D+{days_since} · 총 복무 {total_days}일"

hours = total_sec // 3600
minutes = (total_sec % 3600) // 60
seconds = total_sec % 60

# 시간 자릿수 (최소 2자리, 15336시간처럼 커지면 자동 확장)
h_len = max(2, len(str(hours)))
time_str = f"{hours:0{h_len}d}{minutes:02d}{seconds:02d}"

# === 레이아웃 ===
FONT_SIZE = 56
SLOT_W = 40
SLOT_H = 72
COLON_W = 20
PAD_X = 16
MIN_WIDTH = 340

TOP_TEXT_Y = 28
TIMER_TOP_Y = 30
BASELINE_Y = 56
BOTTOM_TEXT_Y = 114
HEIGHT = 128

timer_width = (h_len + 4) * SLOT_W + 2 * COLON_W
width = max(MIN_WIDTH, timer_width + PAD_X * 2)
start_x = (width - timer_width) / 2

slots = []
for idx in range(h_len):
    power = h_len - 1 - idx
    slots.append((time_str[idx], 10, 3600 * (10 ** power)))
slots.append(":")
slots.append((time_str[h_len], 6, 600))      # 분 십의 자리
slots.append((time_str[h_len + 1], 10, 60))  # 분 일의 자리
slots.append(":")
slots.append((time_str[h_len + 2], 6, 10))   # 초 십의 자리
slots.append((time_str[h_len + 3], 10, 1))   # 초 일의 자리

# === 타이머 숫자 SVG 조립 ===
parts = []
x = 0
for slot in slots:
    if slot == ":":
        parts.append(
            f'    <text x="{x + COLON_W / 2:.1f}" y="{BASELINE_Y - 3}" '
            f'text-anchor="middle" class="digit">:</text>'
        )
        x += COLON_W
        continue

    ch, base, unit = slot
    period = base * unit

    # 100시간(360,000초) 이하 자리만 카운트다운 롤링 애니메이션 적용
    if animate and period <= 360000:
        digits = [str(d) for d in range(base - 1, -1, -1)]
        delay = (period - 1) - (total_sec % period)
        texts = "\n".join(
            f'        <text x="{SLOT_W / 2:.1f}" y="{BASELINE_Y + i * SLOT_H}" '
            f'text-anchor="middle" class="digit">{d}</text>'
            for i, d in enumerate(digits)
        )
        parts.append(
            f'    <g transform="translate({x}, 0)" clip-path="url(#slotClip)">\n'
            f'      <g style="animation: roll{base} {period}s steps({base}, end) -{delay}s infinite;">\n'
            f'{texts}\n'
            f'      </g>\n'
            f'    </g>'
        )
    else:
        parts.append(
            f'    <text x="{x + SLOT_W / 2:.1f}" y="{BASELINE_Y}" '
            f'text-anchor="middle" class="digit">{ch}</text>'
        )
    x += SLOT_W

body = "\n".join(parts)

svg = f"""<svg width="{width}" height="{HEIGHT}" viewBox="0 0 {width} {HEIGHT}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <clipPath id="slotClip">
      <rect x="0" y="0" width="{SLOT_W}" height="{SLOT_H}" />
    </clipPath>
  </defs>
  <style>
    .digit {{
      font-family: ui-monospace, 'SFMono-Regular', 'SF Mono', Menlo, Monaco, Consolas, monospace;
      font-size: {FONT_SIZE}px;
      font-weight: 700;
      fill: #1f2328;
      user-select: none;
    }}
    .label {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif;
      font-size: 14px;
      font-weight: 500;
      fill: #59636e;
      user-select: none;
    }}
    @media (prefers-color-scheme: dark) {{
      .digit {{
        fill: #e6edf3;
      }}
      .label {{
        fill: #9198a1;
      }}
    }}
    @keyframes roll10 {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{10 * SLOT_H}px); }}
    }}
    @keyframes roll6 {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{6 * SLOT_H}px); }}
    }}
  </style>

  <text x="{width / 2:.1f}" y="{TOP_TEXT_Y}" text-anchor="middle" class="label">{top_text}</text>

  <g transform="translate({start_x:.1f}, {TIMER_TOP_Y})">
{body}
  </g>

  <text x="{width / 2:.1f}" y="{BOTTOM_TEXT_Y}" text-anchor="middle" class="label">{bottom_text}</text>
</svg>
"""

OUTPUT_PATH.write_text(svg.strip() + "\n", encoding="utf-8")
