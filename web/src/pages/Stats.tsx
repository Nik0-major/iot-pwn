import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import {
  fetchOverview, fetchWeekly, fetchBadges, fetchHeatmap,
  type StatsOverview, type WeeklyActivity, type Badge, type HeatmapEntry
} from '@/api/client'
import { Flame, Target, BookOpen, Trophy } from 'lucide-react'

export function Stats() {
  const [stats, setStats] = useState<StatsOverview | null>(null)
  const [weekly, setWeekly] = useState<WeeklyActivity[]>([])
  const [badges, setBadges] = useState<Badge[]>([])
  const [heatmap, setHeatmap] = useState<HeatmapEntry[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([fetchOverview(), fetchWeekly(), fetchBadges(), fetchHeatmap()])
      .then(([s, w, b, h]) => { setStats(s); setWeekly(w); setBadges(b); setHeatmap(h) })
      .finally(() => setLoading(false))
  }, [])

  if (loading || !stats) return <div className="animate-pulse space-y-4">{[1,2,3].map(i => <div key={i} className="glow-card rounded-lg h-48" />)}</div>

  return (
    <div className="max-w-6xl space-y-6 animate-fade-in">
      {/* Stats Overview */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MiniStat icon={<Flame className="h-4 w-4" />} label="Current Streak" value={stats.current_streak} suffix="days" color="green" />
        <MiniStat icon={<Target className="h-4 w-4" />} label="Tasks Solved" value={stats.solved_tasks} suffix={`/ ${stats.total_tasks}`} color="blue" />
        <MiniStat icon={<BookOpen className="h-4 w-4" />} label="Points Done" value={stats.completed_points} suffix={`/ ${stats.total_points}`} color="amber" />
        <MiniStat icon={<Trophy className="h-4 w-4" />} label="Badges" value={stats.badges_earned} suffix={`/ ${stats.total_badges}`} color="blue" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Weekly Activity Chart */}
        <div className="glow-card rounded-lg p-5">
          <h3 className="text-xs font-semibold tracking-wider mb-4" style={{ color: 'var(--neon-blue)' }}>
            WEEKLY ACTIVITY
          </h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={weekly.slice(-14)}>
              <XAxis
                dataKey="date"
                tick={{ fontSize: 9, fill: 'hsl(215, 20%, 50%)' }}
                tickFormatter={(v: string) => v.slice(5)}
                axisLine={{ stroke: 'rgba(255,255,255,0.05)' }}
                tickLine={false}
              />
              <YAxis
                tick={{ fontSize: 9, fill: 'hsl(215, 20%, 50%)' }}
                axisLine={false}
                tickLine={false}
                width={20}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#111827', border: '1px solid rgba(0, 212, 255, 0.2)',
                  borderRadius: '8px', fontSize: '11px', color: '#e2e8f0',
                }}
              />
              <Bar dataKey="total" radius={[4, 4, 0, 0]} maxBarSize={24}>
                {weekly.slice(-14).map((entry, i) => (
                  <Cell key={i} fill={entry.total > 0 ? '#00ff41' : 'rgba(255,255,255,0.05)'} fillOpacity={entry.total > 0 ? 0.7 : 1} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Heatmap */}
        <div className="glow-card rounded-lg p-5">
          <h3 className="text-xs font-semibold tracking-wider mb-4" style={{ color: 'var(--neon-blue)' }}>
            CHECK-IN HEATMAP
          </h3>
          <HeatmapGrid data={heatmap} />
        </div>
      </div>

      {/* Badges Gallery */}
      <div className="glow-card rounded-lg p-5">
        <h3 className="text-xs font-semibold tracking-wider mb-4" style={{ color: 'var(--neon-blue)' }}>
          BADGES COLLECTION
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
          {badges.map(badge => (
            <div key={badge.id}
              className={`rounded-lg p-3 border text-center transition-all ${badge.earned ? '' : 'opacity-40'}`}
              style={{
                borderColor: badge.earned ? 'rgba(0, 255, 65, 0.2)' : 'rgba(255,255,255,0.05)',
                backgroundColor: badge.earned ? 'rgba(0, 255, 65, 0.03)' : 'rgba(255,255,255,0.02)',
              }}>
              <span className="text-2xl block mb-1">{badge.icon}</span>
              <p className="text-xs font-medium mb-0.5" style={{ color: badge.earned ? 'var(--neon-green)' : 'hsl(var(--muted-foreground))' }}>
                {badge.name}
              </p>
              <p className="text-[10px]" style={{ color: 'hsl(var(--muted-foreground))' }}>
                {badge.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function MiniStat({ icon, label, value, suffix, color }: {
  icon: React.ReactNode; label: string; value: number; suffix: string;
  color: 'green' | 'blue' | 'amber'
}) {
  const colors = {
    green: 'var(--neon-green)', blue: 'var(--neon-blue)', amber: 'var(--neon-amber)',
  }

  return (
    <div className="glow-card rounded-lg p-4">
      <div className="flex items-center gap-2 mb-1.5" style={{ color: colors[color] }}>
        {icon}
        <span className="text-[10px] uppercase tracking-wider">{label}</span>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="text-xl font-bold" style={{ color: colors[color] }}>{value}</span>
        <span className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>{suffix}</span>
      </div>
    </div>
  )
}

function HeatmapGrid({ data }: { data: HeatmapEntry[] }) {
  const countMap = new Map(data.map(d => [d.date, d.count]))
  const today = new Date()
  const cells: { date: string; count: number }[] = []

  for (let i = 89; i >= 0; i--) {
    const d = new Date(today)
    d.setDate(d.getDate() - i)
    const dateStr = d.toISOString().slice(0, 10)
    cells.push({ date: dateStr, count: countMap.get(dateStr) || 0 })
  }

  const getColor = (count: number) => {
    if (count === 0) return 'rgba(255,255,255,0.03)'
    if (count === 1) return 'rgba(0, 255, 65, 0.2)'
    if (count === 2) return 'rgba(0, 255, 65, 0.4)'
    return 'rgba(0, 255, 65, 0.7)'
  }

  return (
    <div className="flex flex-wrap gap-1">
      {cells.map(cell => (
        <div key={cell.date} className="w-3 h-3 rounded-sm transition-colors"
          style={{ backgroundColor: getColor(cell.count) }}
          title={`${cell.date}: ${cell.count} check-ins`} />
      ))}
    </div>
  )
}
