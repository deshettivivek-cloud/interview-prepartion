TAILWIND = """
<script src="https://cdn.tailwindcss.com"></script>
<script>
tailwind.config = {
  theme: {
    extend: {
      fontFamily: {
        sans: ['Plus Jakarta Sans', 'sans-serif'],
        display: ['Sora', 'sans-serif'],
      },
      colors: {
        brand: {
          50:  '#EEF0FF',
          100: '#DDE1FF',
          200: '#BCC3FF',
          300: '#8B93FF',
          400: '#6366F1',
          500: '#5B5FED',
          600: '#4347D9',
          700: '#3335B5',
          800: '#252792',
          900: '#1A1D78',
        },
        surface: {
          50:  '#FAFBFF',
          100: '#F0F2FF',
          200: '#E8EAFF',
        },
      },
      boxShadow: {
        'soft':  '0 2px 15px rgba(91,95,237,0.08)',
        'card':  '0 4px 24px rgba(91,95,237,0.10)',
        'hover': '0 8px 30px rgba(91,95,237,0.18)',
        'glow':  '0 0 40px rgba(91,95,237,0.20)',
      },
      borderRadius: {
        'xl2': '1.25rem',
        'xl3': '1.5rem',
      },
      animation: {
        'fade-in':    'fadeIn 0.4s ease-out',
        'slide-up':   'slideUp 0.4s ease-out',
        'slide-right':'slideRight 0.3s ease-out',
        'pulse-soft': 'pulseSoft 2s infinite',
        'bounce-soft':'bounceSoft 1s infinite',
        'spin-slow':  'spin 3s linear infinite',
        'progress':   'progress 1s ease-out',
      },
      keyframes: {
        fadeIn:    { from: { opacity: '0' },              to: { opacity: '1' } },
        slideUp:   { from: { opacity: '0', transform: 'translateY(20px)' }, to: { opacity: '1', transform: 'translateY(0)' } },
        slideRight:{ from: { opacity: '0', transform: 'translateX(-20px)' }, to: { opacity: '1', transform: 'translateX(0)' } },
        pulseSoft: { '0%,100%': { opacity: '1' }, '50%': { opacity: '0.6' } },
        bounceSoft:{ '0%,100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-6px)' } },
        progress:  { from: { width: '0%' }, to: { width: '100%' } },
      },
    }
  }
}
</script>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Sora:wght@600;700;800&display=swap" rel="stylesheet">
<style>
  .stApp { background: #0B0F19 !important; }
  section[data-testid="stSidebar"] { background: #0D1322 !important; border-right: 1px solid rgba(255,255,255,0.06) !important; box-shadow: 4px 0 20px rgba(0,0,0,0.3) !important; }
  section[data-testid="stSidebar"] * { color: #F9FAFB !important; }
  .stButton > button { all: unset; display: block; width: 100%; text-align: center; cursor: pointer; background: linear-gradient(135deg,#5B5FED,#8B5CF6) !important; color: white !important; border-radius: 14px !important; padding: 0.7rem 1.5rem !important; font-weight: 600 !important; font-size: 0.95rem !important; box-shadow: 0 4px 15px rgba(91,95,237,0.25) !important; transition: all 0.25s !important; }
  .stButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 8px 25px rgba(91,95,237,0.35) !important; }
  .stTextArea textarea { background: #161F30 !important; border: 1.5px solid rgba(255,255,255,0.1) !important; border-radius: 14px !important; color: #F9FAFB !important; font-size: 0.95rem !important; }
  .stTextArea textarea:focus { border-color: #5B5FED !important; box-shadow: 0 0 0 4px rgba(91,95,237,0.1) !important; }
  .stSelectbox > div > div { background: #161F30 !important; border: 1.5px solid rgba(255,255,255,0.1) !important; border-radius: 14px !important; color: #F9FAFB !important; }
  .stSelectbox * { color: #F9FAFB !important; background: #161F30 !important; }
  .stProgress > div > div { background: linear-gradient(90deg,#5B5FED,#8B5CF6,#00C9A7) !important; border-radius: 10px !important; }
  .stTabs [data-baseweb="tab-list"] { background: #161F30 !important; border-radius: 14px !important; padding: 4px !important; }
  .stTabs [aria-selected="true"] { background: #1E293B !important; color: #5B5FED !important; font-weight: 600 !important; border-radius: 10px !important; }
  div[data-testid="metric-container"] { background: #161F30 !important; border: 1px solid rgba(255,255,255,0.1) !important; border-radius: 18px !important; box-shadow: 0 2px 12px rgba(0,0,0,0.3) !important; }
  div[data-testid="metric-container"] * { color: #F9FAFB !important; }
  .stExpander { border: 1px solid rgba(255,255,255,0.08) !important; border-radius: 14px !important; background: #111827 !important; }
  .stExpander * { color: #F9FAFB !important; }
  input[type="range"] { accent-color: #5B5FED !important; }
  .stFileUploader { border: 2px dashed #5B5FED !important; border-radius: 16px !important; background: #161F30 !important; }
  .stFileUploader * { color: #F9FAFB !important; }
</style>
"""

def card(content, extra_classes=""):
    return f'<div class="rounded-2xl shadow-card p-6 animate-fade-in {extra_classes}" style="background-color: #111827 !important; border: 1px solid rgba(255,255,255,0.06) !important;">{content}</div>'

def badge(text, color="brand"):
    colors = {
        "brand":   "background-color: rgba(91,95,237,0.15) !important; color: #8B93FF !important; border: 1px solid rgba(91,95,237,0.3) !important;",
        "green":   "background-color: rgba(16,185,129,0.15) !important; color: #10B981 !important; border: 1px solid rgba(16,185,129,0.3) !important;",
        "yellow":  "background-color: rgba(245,158,11,0.15) !important; color: #F59E0B !important; border: 1px solid rgba(245,158,11,0.3) !important;",
        "red":     "background-color: rgba(239,68,68,0.15) !important; color: #EF4444 !important; border: 1px solid rgba(239,68,68,0.3) !important;",
        "gray":    "background-color: rgba(255,255,255,0.08) !important; color: #9CA3AF !important; border: 1px solid rgba(255,255,255,0.15) !important;",
    }
    style = colors.get(color, colors["brand"])
    return f'<span class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold" style="{style}">{text}</span>'

def difficulty_badge(level):
    mapping = {
        "Easy":   ("background-color: rgba(16,185,129,0.15) !important; color: #10B981 !important; border: 1px solid rgba(16,185,129,0.3) !important;", "●"),
        "Medium": ("background-color: rgba(245,158,11,0.15) !important; color: #F59E0B !important; border: 1px solid rgba(245,158,11,0.3) !important;", "●"),
        "Hard":   ("background-color: rgba(239,68,68,0.15) !important; color: #EF4444 !important; border: 1px solid rgba(239,68,68,0.3) !important;", "●"),
    }
    style, dot = mapping.get(level, mapping["Medium"])
    return f'<span class="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold" style="{style}">{dot} {level}</span>'

def score_ring(score, size="lg"):
    if score >= 7:   color, bg = "#10B981", "rgba(16,185,129,0.1)"
    elif score >= 4: color, bg = "#F59E0B", "rgba(245,158,11,0.1)"
    else:            color, bg = "#EF4444", "rgba(239,68,68,0.1)"
    dim = "80px" if size == "lg" else "56px"
    font = "1.6rem" if size == "lg" else "1.1rem"
    return f'''
    <div style="width:{dim};height:{dim};border-radius:50%;background:{bg};
         border:3px solid {color};display:flex;align-items:center;
         justify-content:center;font-weight:800;font-size:{font};
         color:{color};font-family:Sora,sans-serif;box-shadow:0 4px 12px {color}33;">
      {score}
    </div>'''

def skill_tag(skill, matched=True):
    if matched:
        return f'<span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium mr-1 mb-1" style="background-color: rgba(16,185,129,0.15) !important; color: #10B981 !important; border: 1px solid rgba(16,185,129,0.3) !important;">✓ {skill}</span>'
    return f'<span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium mr-1 mb-1" style="background-color: rgba(239,68,68,0.15) !important; color: #EF4444 !important; border: 1px solid rgba(239,68,68,0.3) !important;">✗ {skill}</span>'

def section_header(title, subtitle="", icon=""):
    return f'''
    <div class="mb-6 animate-slide-up">
      <div class="flex items-center gap-3 mb-1">
        <span class="text-2xl">{icon}</span>
        <h2 class="font-display text-2xl font-bold" style="color: #F9FAFB !important;">{title}</h2>
      </div>
      {f'<p class="text-sm ml-10" style="color: #9CA3AF !important;">{subtitle}</p>' if subtitle else ''}
    </div>'''

def stat_card(icon, value, label, color="brand"):
    colors = {
        "brand":  ("background-color: rgba(91,95,237,0.15) !important;",  "color: #8B93FF !important;"),
        "green":  ("background-color: rgba(16,185,129,0.15) !important;",  "color: #10B981 !important;"),
        "yellow": ("background-color: rgba(245,158,11,0.15) !important;", "color: #F59E0B !important;"),
        "red":    ("background-color: rgba(239,68,68,0.15) !important;",    "color: #EF4444 !important;"),
    }
    icon_bg, icon_col = colors.get(color, colors["brand"])
    return f'''
    <div class="rounded-2xl shadow-soft p-5 flex items-center gap-4 animate-fade-in" style="background-color: #111827 !important; border: 1px solid rgba(255,255,255,0.06) !important;">
      <div class="w-12 h-12 rounded-xl flex items-center justify-center text-xl" style="{icon_bg} {icon_col}">{icon}</div>
      <div>
        <div class="text-2xl font-bold font-display" style="color: #F9FAFB !important;">{value}</div>
        <div class="text-xs font-medium" style="color: #9CA3AF !important;">{label}</div>
      </div>
    </div>'''

def progress_steps(steps, current):
    items = ""
    for i, step in enumerate(steps):
        if i < current:
            dot_cls = "w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold"
            dot_style = "background-color: #5B5FED !important; color: #FFFFFF !important;"
            line_style = "background-color: #5B5FED !important;"
            label_style = "color: #8B93FF !important; font-weight: 600;"
            icon = "✓"
        elif i == current:
            dot_cls = "w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold ring-4"
            dot_style = "background-color: #5B5FED !important; color: #FFFFFF !important; box-shadow: 0 0 0 4px rgba(91,95,237,0.2) !important;"
            line_style = "background-color: rgba(255,255,255,0.1) !important;"
            label_style = "color: #F9FAFB !important; font-weight: 700;"
            icon = str(i + 1)
        else:
            dot_cls = "w-8 h-8 rounded-full flex items-center justify-center text-xs font-semibold"
            dot_style = "background-color: rgba(255,255,255,0.08) !important; color: #9CA3AF !important;"
            line_style = "background-color: rgba(255,255,255,0.1) !important;"
            label_style = "color: #9CA3AF !important;"
            icon = str(i + 1)
        
        connector = f'<div class="flex-1 h-0.5" style="{line_style}"></div>' if i < len(steps) - 1 else ""
        items += f'''
        <div class="flex flex-col items-center">
          <div class="{dot_cls}" style="{dot_style}">{icon}</div>
          <span class="text-xs mt-1" style="{label_style}">{step}</span>
        </div>
        {connector}'''
        
    return f'<div class="flex items-start justify-between px-4 py-3 rounded-2xl shadow-soft mb-6" style="background-color: #111827 !important; border: 1px solid rgba(255,255,255,0.06) !important;">{items}</div>'
