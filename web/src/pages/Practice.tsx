import { useEffect, useState } from 'react'
import { Swords, Star, CheckCircle2, Play, Filter } from 'lucide-react'
import { fetchTasks, startAttempt, type PracticeTask } from '@/api/client'

export function Practice() {
  const [tasks, setTasks] = useState<PracticeTask[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('')
  const [showSolved, setShowSolved] = useState<boolean | undefined>(undefined)

  useEffect(() => {
    fetchTasks({ category: filter || undefined, solved: showSolved })
      .then(setTasks)
      .finally(() => setLoading(false))
  }, [filter, showSolved])

  const handleStart = async (task: PracticeTask) => {
    const attempt = await startAttempt(task.id)
    alert(`Attempt #${attempt.id} started for "${task.title}". Good luck!`)
  }

  const categories = ['', 'pwn', 'firmware', 'iot_protocol']
  const catLabels: Record<string, string> = {
    '': 'All', pwn: 'PWN', firmware: 'Firmware', iot_protocol: 'IoT Protocol',
  }
  const catColors: Record<string, { color: string; bg: string }> = {
    pwn: { color: 'var(--neon-red)', bg: 'rgba(255, 0, 64, 0.1)' },
    firmware: { color: 'var(--neon-blue)', bg: 'rgba(0, 212, 255, 0.1)' },
    iot_protocol: { color: 'var(--neon-amber)', bg: 'rgba(255, 176, 0, 0.1)' },
    reverse: { color: 'var(--neon-green)', bg: 'rgba(0, 255, 65, 0.1)' },
  }

  if (loading) return <div className="animate-pulse space-y-4">{[1,2,3].map(i => <div key={i} className="glow-card rounded-lg h-32" />)}</div>

  return (
    <div className="max-w-5xl space-y-6 animate-fade-in">
      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <Filter className="h-4 w-4" style={{ color: 'hsl(var(--muted-foreground))' }} />
        {categories.map(cat => (
          <button key={cat} onClick={() => setFilter(cat)}
            className="text-xs px-3 py-1.5 rounded-md border transition-all"
            style={{
              color: filter === cat ? 'var(--neon-blue)' : 'hsl(var(--muted-foreground))',
              borderColor: filter === cat ? 'rgba(0, 212, 255, 0.3)' : 'rgba(255,255,255,0.1)',
              backgroundColor: filter === cat ? 'rgba(0, 212, 255, 0.05)' : 'transparent',
            }}>
            {catLabels[cat]}
          </button>
        ))}
        <div className="ml-auto flex gap-2">
          {[undefined, false, true].map(val => (
            <button key={String(val)} onClick={() => setShowSolved(val)}
              className="text-xs px-2 py-1 rounded-md border transition-all"
              style={{
                color: showSolved === val ? 'var(--neon-green)' : 'hsl(var(--muted-foreground))',
                borderColor: showSolved === val ? 'rgba(0, 255, 65, 0.3)' : 'rgba(255,255,255,0.1)',
                backgroundColor: showSolved === val ? 'rgba(0, 255, 65, 0.05)' : 'transparent',
              }}>
              {val === undefined ? 'All' : val ? 'Solved' : 'Open'}
            </button>
          ))}
        </div>
      </div>

      {/* Task Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {tasks.map((task, i) => {
          const cc = catColors[task.category] || catColors.pwn
          return (
            <div key={task.id} className={`glow-card rounded-lg p-4 flex flex-col animate-fade-in stagger-${(i % 6) + 1}`}>
              {/* Header */}
              <div className="flex items-start justify-between mb-3">
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded uppercase tracking-wider"
                  style={{ color: cc.color, backgroundColor: cc.bg }}>
                  {task.category}
                </span>
                {task.solved && <CheckCircle2 className="h-4 w-4 shrink-0" style={{ color: 'var(--neon-green)' }} />}
              </div>

              {/* Title */}
              <h3 className="text-sm font-bold mb-2" style={{ color: 'hsl(var(--foreground))' }}>
                {task.title}
              </h3>

              {/* Description */}
              <p className="text-xs leading-relaxed mb-3 flex-1"
                style={{ color: 'hsl(var(--muted-foreground))' }}>
                {task.description.slice(0, 120)}{task.description.length > 120 ? '...' : ''}
              </p>

              {/* Footer */}
              <div className="flex items-center justify-between pt-2 border-t"
                style={{ borderColor: 'rgba(255,255,255,0.05)' }}>
                <div className="flex items-center gap-0.5">
                  {[...Array(5)].map((_, si) => (
                    <Star key={si} className="h-3 w-3"
                      style={{
                        color: si < task.difficulty ? 'var(--neon-amber)' : 'rgba(255,255,255,0.1)',
                        fill: si < task.difficulty ? 'var(--neon-amber)' : 'none',
                      }} />
                  ))}
                </div>
                {!task.solved && (
                  <button onClick={() => handleStart(task)}
                    className="text-xs px-2.5 py-1 rounded-md border flex items-center gap-1 transition-colors"
                    style={{ color: 'var(--neon-green)', borderColor: 'rgba(0, 255, 65, 0.3)', backgroundColor: 'rgba(0, 255, 65, 0.05)' }}>
                    <Play className="h-3 w-3" /> Start
                  </button>
                )}
              </div>
            </div>
          )
        })}
      </div>

      {tasks.length === 0 && (
        <div className="glow-card rounded-lg p-12 text-center">
          <Swords className="h-10 w-10 mx-auto mb-3" style={{ color: 'hsl(var(--muted-foreground))' }} />
          <p className="text-sm" style={{ color: 'hsl(var(--muted-foreground))' }}>No tasks match your filters.</p>
        </div>
      )}
    </div>
  )
}
