import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Wifi, Bug } from 'lucide-react'
import { fetchPaths, type PathSummary } from '@/api/client'

export function LearningPaths() {
  const [paths, setPaths] = useState<PathSummary[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchPaths().then(setPaths).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="animate-pulse space-y-4">{[1,2].map(i => <div key={i} className="glow-card rounded-lg h-48" />)}</div>

  const domainIcons: Record<string, React.ReactNode> = {
    iot: <Wifi className="h-6 w-6" />,
    pwn: <Bug className="h-6 w-6" />,
  }

  const domainColors: Record<string, { primary: string; bg: string; border: string; glow: string }> = {
    iot: { primary: 'var(--neon-blue)', bg: 'rgba(0, 212, 255, 0.05)', border: 'rgba(0, 212, 255, 0.2)', glow: 'rgba(0, 212, 255, 0.1)' },
    pwn: { primary: 'var(--neon-red)', bg: 'rgba(255, 0, 64, 0.05)', border: 'rgba(255, 0, 64, 0.2)', glow: 'rgba(255, 0, 64, 0.1)' },
  }

  return (
    <div className="max-w-4xl space-y-6 animate-fade-in">
      <p className="text-sm" style={{ color: 'hsl(var(--muted-foreground))' }}>
        Choose a learning path and start your security journey. Each path contains structured stages from beginner to advanced.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {paths.map((path, i) => {
          const colors = domainColors[path.domain] || domainColors.iot
          return (
            <Link
              key={path.id}
              to={`/paths/${path.id}`}
              className={`glow-card rounded-xl p-6 block group animate-fade-in stagger-${i + 1}`}
              style={{ borderColor: colors.border }}
            >
              {/* Header */}
              <div className="flex items-center gap-3 mb-4">
                <div className="h-10 w-10 rounded-lg flex items-center justify-center"
                  style={{ backgroundColor: colors.bg, color: colors.primary }}>
                  {domainIcons[path.domain] || path.icon}
                </div>
                <div>
                  <h3 className="text-sm font-bold" style={{ color: 'hsl(var(--foreground))' }}>
                    {path.name}
                  </h3>
                  <span className="text-[10px] uppercase tracking-wider font-semibold"
                    style={{ color: colors.primary }}>
                    {path.domain.toUpperCase()}
                  </span>
                </div>
              </div>

              {/* Description */}
              <p className="text-xs leading-relaxed mb-4"
                style={{ color: 'hsl(var(--muted-foreground))' }}>
                {path.description}
              </p>

              {/* Progress */}
              <div className="mb-3">
                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-[10px] uppercase tracking-wider"
                    style={{ color: 'hsl(var(--muted-foreground))' }}>Progress</span>
                  <span className="text-xs font-bold" style={{ color: colors.primary }}>
                    {path.completion_percent.toFixed(1)}%
                  </span>
                </div>
                <div className="h-1.5 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.05)' }}>
                  <div
                    className="h-full rounded-full transition-all duration-700"
                    style={{
                      width: `${path.completion_percent}%`,
                      backgroundColor: colors.primary,
                      boxShadow: `0 0 8px ${colors.glow}`,
                    }}
                  />
                </div>
              </div>

              {/* Footer */}
              <div className="flex items-center justify-between pt-2 border-t"
                style={{ borderColor: 'rgba(255,255,255,0.05)' }}>
                <span className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>
                  {path.completed_points}/{path.total_points} points
                </span>
                <span className="text-xs flex items-center gap-1 transition-transform group-hover:translate-x-1"
                  style={{ color: colors.primary }}>
                  Enter <ArrowRight className="h-3 w-3" />
                </span>
              </div>
            </Link>
          )
        })}
      </div>
    </div>
  )
}
