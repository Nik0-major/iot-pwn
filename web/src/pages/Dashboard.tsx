import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Flame, Target, BookOpen, Trophy, CheckCircle2,
  Clock, Zap, ArrowRight
} from 'lucide-react'
import {
  fetchOverview, fetchDailyTasks, fetchBadges,
  completeDailyTask, createCheckin,
  type StatsOverview, type DailyTask, type Badge
} from '@/api/client'

export function Dashboard() {
  const [stats, setStats] = useState<StatsOverview | null>(null)
  const [tasks, setTasks] = useState<DailyTask[]>([])
  const [badges, setBadges] = useState<Badge[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([fetchOverview(), fetchDailyTasks(), fetchBadges()])
      .then(([s, t, b]) => { setStats(s); setTasks(t); setBadges(b) })
      .finally(() => setLoading(false))
  }, [])

  const handleComplete = async (task: DailyTask) => {
    await completeDailyTask(task.id)
    await createCheckin({ activity: task.task_type, point_id: task.point_id ?? undefined, task_id: task.task_id ?? undefined })
    const [s, t] = await Promise.all([fetchOverview(), fetchDailyTasks()])
    setStats(s); setTasks(t)
  }

  if (loading) return <LoadingSkeleton />

  const earnedBadges = badges.filter(b => b.earned)

  return (
    <div className="space-y-6 max-w-6xl animate-fade-in">
      {/* Hero Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard icon={<Flame />} label="Current Streak" value={`${stats?.current_streak ?? 0}`} unit="days" color="green" />
        <StatCard icon={<Target />} label="Tasks Solved" value={`${stats?.solved_tasks ?? 0}`} unit={`/ ${stats?.total_tasks ?? 0}`} color="blue" />
        <StatCard icon={<BookOpen />} label="Knowledge Points" value={`${stats?.completed_points ?? 0}`} unit={`/ ${stats?.total_points ?? 0}`} color="amber" />
        <StatCard icon={<Trophy />} label="Badges Earned" value={`${stats?.badges_earned ?? 0}`} unit={`/ ${stats?.total_badges ?? 0}`} color="blue" />
      </div>

      {/* Progress Bar */}
      {stats && stats.total_points > 0 && (
        <div className="glow-card rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-medium" style={{ color: 'hsl(var(--muted-foreground))' }}>OVERALL PROGRESS</span>
            <span className="text-xs font-bold" style={{ color: 'var(--neon-green)' }}>
              {((stats.completed_points / stats.total_points) * 100).toFixed(1)}%
            </span>
          </div>
          <div className="progress-bar h-2">
            <div className="progress-bar-fill h-full" style={{ width: `${(stats.completed_points / stats.total_points) * 100}%` }} />
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Daily Tasks */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold tracking-wider" style={{ color: 'var(--neon-blue)' }}>
              <span className="terminal-prompt" />TODAY'S MISSIONS
            </h2>
            <span className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>
              {tasks.filter(t => t.completed).length}/{tasks.length} completed
            </span>
          </div>

          {tasks.length === 0 ? (
            <div className="glow-card rounded-lg p-8 text-center">
              <Zap className="h-8 w-8 mx-auto mb-3" style={{ color: 'hsl(var(--muted-foreground))' }} />
              <p className="text-sm" style={{ color: 'hsl(var(--muted-foreground))' }}>No tasks yet. Start your learning journey!</p>
            </div>
          ) : (
            <div className="space-y-3">
              {tasks.map((task, i) => (
                <div
                  key={task.id}
                  className={`glow-card rounded-lg p-4 animate-fade-in stagger-${i + 1}`}
                  style={task.completed ? { borderColor: 'rgba(0, 255, 65, 0.2)' } : undefined}
                >
                  <div className="flex items-start gap-3">
                    <button
                      onClick={() => !task.completed && handleComplete(task)}
                      className="mt-0.5 shrink-0"
                      disabled={task.completed}
                    >
                      <CheckCircle2
                        className="h-5 w-5 transition-colors"
                        style={{ color: task.completed ? 'var(--neon-green)' : 'hsl(var(--muted-foreground))' }}
                      />
                    </button>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <TaskTypeBadge type={task.task_type} />
                        <span className={`text-sm font-medium ${task.completed ? 'line-through opacity-50' : ''}`}
                          style={{ color: 'hsl(var(--foreground))' }}>
                          {task.title}
                        </span>
                      </div>
                      <p className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>
                        {task.description}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Right Panel */}
        <div className="space-y-4">
          {/* Streak Card */}
          <div className="glow-green-card rounded-lg p-5">
            <div className="flex items-center gap-2 mb-3">
              <Flame className="h-4 w-4" style={{ color: 'var(--neon-green)' }} />
              <span className="text-xs font-semibold tracking-wider" style={{ color: 'var(--neon-green)' }}>STREAK</span>
            </div>
            <div className="flex items-baseline gap-1">
              <span className="text-4xl font-bold animate-count-up neon-text-green">
                {stats?.current_streak ?? 0}
              </span>
              <span className="text-sm" style={{ color: 'hsl(var(--muted-foreground))' }}>days</span>
            </div>
            <p className="text-xs mt-2" style={{ color: 'hsl(var(--muted-foreground))' }}>
              Best: {stats?.longest_streak ?? 0} days
            </p>
          </div>

          {/* Badges */}
          <div className="glow-card rounded-lg p-5">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold tracking-wider" style={{ color: 'var(--neon-blue)' }}>BADGES</span>
              <Link to="/stats" className="text-xs flex items-center gap-1 transition-colors"
                style={{ color: 'hsl(var(--muted-foreground))' }}>
                View all <ArrowRight className="h-3 w-3" />
              </Link>
            </div>
            {earnedBadges.length === 0 ? (
              <p className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>
                No badges earned yet. Keep learning!
              </p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {earnedBadges.slice(0, 6).map(badge => (
                  <div key={badge.id} className="flex items-center gap-1.5 px-2 py-1 rounded-full text-xs border"
                    style={{ borderColor: 'rgba(0, 255, 65, 0.2)', backgroundColor: 'rgba(0, 255, 65, 0.05)' }}
                    title={badge.description}>
                    <span>{badge.icon}</span>
                    <span style={{ color: 'var(--neon-green)' }}>{badge.name}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Quick Links */}
          <div className="glow-card rounded-lg p-5">
            <span className="text-xs font-semibold tracking-wider block mb-3"
              style={{ color: 'var(--neon-blue)' }}>QUICK ACCESS</span>
            <div className="space-y-2">
              <Link to="/paths" className="flex items-center gap-2 text-sm py-1.5 transition-colors hover:translate-x-1"
                style={{ color: 'hsl(var(--foreground))' }}>
                <BookOpen className="h-3.5 w-3.5" style={{ color: 'var(--neon-blue)' }} /> Learning Paths
              </Link>
              <Link to="/practice" className="flex items-center gap-2 text-sm py-1.5 transition-colors hover:translate-x-1"
                style={{ color: 'hsl(var(--foreground))' }}>
                <Target className="h-3.5 w-3.5" style={{ color: 'var(--neon-red)' }} /> Practice Tasks
              </Link>
              <Link to="/toolbox" className="flex items-center gap-2 text-sm py-1.5 transition-colors hover:translate-x-1"
                style={{ color: 'hsl(var(--foreground))' }}>
                <Clock className="h-3.5 w-3.5" style={{ color: 'var(--neon-amber)' }} /> Security Tools
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon, label, value, unit, color }: {
  icon: React.ReactNode; label: string; value: string; unit: string;
  color: 'green' | 'blue' | 'amber'
}) {
  const colors = {
    green: { text: 'var(--neon-green)', bg: 'rgba(0, 255, 65, 0.05)', border: 'rgba(0, 255, 65, 0.15)' },
    blue: { text: 'var(--neon-blue)', bg: 'rgba(0, 212, 255, 0.05)', border: 'rgba(0, 212, 255, 0.15)' },
    amber: { text: 'var(--neon-amber)', bg: 'rgba(255, 176, 0, 0.05)', border: 'rgba(255, 176, 0, 0.15)' },
  }
  const c = colors[color]

  return (
    <div className="glow-card rounded-lg p-4" style={{ borderColor: c.border }}>
      <div className="flex items-center gap-2 mb-2">
        <div className="h-7 w-7 rounded-md flex items-center justify-center" style={{ backgroundColor: c.bg, color: c.text }}>
          {icon}
        </div>
        <span className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>{label}</span>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="text-2xl font-bold" style={{ color: c.text }}>{value}</span>
        <span className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>{unit}</span>
      </div>
    </div>
  )
}

function TaskTypeBadge({ type }: { type: string }) {
  const config: Record<string, { label: string; color: string; bg: string }> = {
    study: { label: 'Study', color: 'var(--neon-blue)', bg: 'rgba(0, 212, 255, 0.1)' },
    practice: { label: 'Practice', color: 'var(--neon-red)', bg: 'rgba(255, 0, 64, 0.1)' },
    tool_exploration: { label: 'Tool', color: 'var(--neon-amber)', bg: 'rgba(255, 176, 0, 0.1)' },
    review: { label: 'Review', color: 'var(--neon-green)', bg: 'rgba(0, 255, 65, 0.1)' },
  }
  const c = config[type] || config.study

  return (
    <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded uppercase tracking-wider"
      style={{ color: c.color, backgroundColor: c.bg }}>
      {c.label}
    </span>
  )
}

function LoadingSkeleton() {
  return (
    <div className="space-y-6 max-w-6xl animate-pulse">
      <div className="grid grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="glow-card rounded-lg p-4 h-24" />
        ))}
      </div>
      <div className="glow-card rounded-lg h-10" />
      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2 space-y-3">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="glow-card rounded-lg h-20" />
          ))}
        </div>
        <div className="space-y-4">
          <div className="glow-card rounded-lg h-32" />
          <div className="glow-card rounded-lg h-32" />
        </div>
      </div>
    </div>
  )
}
