export const SCENES = [
  {
    key:   'historical',
    name:  '历史古迹',
    desc:  '文化遗址 · 古建 · 寺庙',
    color: '#004098',
  },
  {
    key:   'natural',
    name:  '自然山水',
    desc:  '山岳 · 森林 · 湖泊湿地',
    color: '#005A8B',
  },
  {
    key:   'coastal',
    name:  '海滨滨水',
    desc:  '海岸 · 沙滩 · 港湾水上',
    color: '#0077B6',
  },
  {
    key:   'desert',
    name:  '沙漠西域',
    desc:  '大漠 · 戈壁 · 丝路遗迹',
    color: '#002D70',
  },
  {
    key:   'park',
    name:  '城市公园',
    desc:  '都市绿地 · 生态 · 休闲',
    color: '#1A5BAE',
  },
]

export const THEMES = {
  historical: {
    '--c-gold-dark': '#002D70',
    '--c-gold':      '#004098',
    '--c-gold-2':    '#1A5BAE',
    '--c-gold-3':    '#97CBE0',
    '--c-gold-bg':   '#E9F3FF',
    '--c-gold-bdr':  '#C9D8E5',
  },
  natural: {
    '--c-gold-dark': '#003D5C',
    '--c-gold':      '#005A8B',
    '--c-gold-2':    '#0077B6',
    '--c-gold-3':    '#7CC4D8',
    '--c-gold-bg':   '#EAF4FB',
    '--c-gold-bdr':  '#ACD4ED',
  },
  coastal: {
    '--c-gold-dark': '#004A70',
    '--c-gold':      '#0077B6',
    '--c-gold-2':    '#0096C7',
    '--c-gold-3':    '#60C0E8',
    '--c-gold-bg':   '#E4F6FF',
    '--c-gold-bdr':  '#98D0ED',
  },
  desert: {
    '--c-gold-dark': '#001A4A',
    '--c-gold':      '#002D70',
    '--c-gold-2':    '#004098',
    '--c-gold-3':    '#7CA8D4',
    '--c-gold-bg':   '#E4EDF8',
    '--c-gold-bdr':  '#A4C0DC',
  },
  park: {
    '--c-gold-dark': '#003D5C',
    '--c-gold':      '#1A5BAE',
    '--c-gold-2':    '#2580C8',
    '--c-gold-3':    '#90C4E4',
    '--c-gold-bg':   '#E8F2FA',
    '--c-gold-bdr':  '#B0CCE4',
  },
}

export function applyTheme(sceneType) {
  const theme = THEMES[sceneType] || THEMES.historical
  const root = document.documentElement
  Object.entries(theme).forEach(([key, val]) => root.style.setProperty(key, val))
}
