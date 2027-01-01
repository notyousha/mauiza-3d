// The start of a few recent Makkah night prayers, to find the congregation's own Aameen : node aameen.mjs
import { recentDays } from './_prayers.mjs'
const d = await recentDays(); const all = Object.values(d).flat().filter((x) => x.place === 'makkah' && ['isha', 'maghrib', 'fajr'].includes(x.prayer))
const pick = [...all.filter((x) => /ياسر/.test(x.ar)), ...all].filter((x, i, a) => a.indexOf(x) === i).slice(0, 5)
for (const x of pick) console.log(x.id, x.date, x.prayer, x.imam, x.url)
