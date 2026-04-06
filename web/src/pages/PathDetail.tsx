import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import {
  ChevronDown, ChevronRight, CheckCircle2, Circle, Clock,
  ExternalLink, ArrowLeft, BookOpen
} from 'lucide-react'
import { fetchPath, updateProgress, type PathDetail as PathDetailType, type KnowledgePoint } from '@/api/client'

export function PathDetail() {
  const { pathId } = useParams()
  const [path, setPath] = useState<PathDetailType | null>(null)
  const [expandedPoints, setExpandedPoints] = useState<Set<number>>(new Set())
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (pathId) fetchPath(Number(pathId)).then(setPath).finally(() => setLoading(false))
  }, [pathId])

  const togglePoint = (id: number) => {
    const next = new Set(expandedPoints)
    next.has(id) ? next.delete(id) : next.add(id)
    setExpandedPoints(next)
  }

  const handleProgress = async (point: KnowledgePoint, status: string) => {
    await updateProgress(point.id, { status })
    if (pathId) {
      const updated = await fetchPath(Number(pathId))
      setPath(updated)
    }
  }

  if (loading || !path) return <div className="animate-pulse"><div className="glow-card rounded-lg h-96" /></div>

  const levelColors: Record<string, { primary: string; bg: string; border: string }> = {
    beginner: { primary: 'var(--neon-green)', bg: 'rgba(0, 255, 65, 0.05)', border: 'rgba(0, 255, 65, 0.2)' },
    intermediate: { primary: 'var(--neon-amber)', bg: 'rgba(255, 176, 0, 0.05)', border: 'rgba(255, 176, 0, 0.2)' },
    advanced: { primary: 'var(--neon-red)', bg: 'rgba(255, 0, 64, 0.05)', border: 'rgba(255, 0, 64, 0.2)' },
  }

  return (
    <div className="max-w-4xl space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <Link to="/paths" className="text-xs flex items-center gap-1 mb-3 transition-colors"
          style={{ color: 'hsl(var(--muted-foreground))' }}>
          <ArrowLeft className="h-3 w-3" /> Back to Paths
        </Link>
        <div className="flex items-center gap-3">
          <span className="text-2xl">{path.icon}</span>
          <div>
            <h1 className="text-lg font-bold" style={{ color: 'hsl(var(--foreground))' }}>{path.name}</h1>
            <p className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>{path.description}</p>
          </div>
        </div>
        <div className="mt-3">
          <div className="flex items-center justify-between mb-1">
            <span className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>Overall Progress</span>
            <span className="text-xs font-bold" style={{ color: 'var(--neon-green)' }}>{path.completion_percent}%</span>
          </div>
          <div className="progress-bar h-2">
            <div className="progress-bar-fill h-full" style={{ width: `${path.completion_percent}%` }} />
          </div>
        </div>
      </div>

      {/* Stages */}
      {path.stages.map((stage, si) => {
        const colors = levelColors[stage.level] || levelColors.beginner
        const completedInStage = stage.knowledge_points.filter(p => p.status === 'completed').length
        return (
          <div key={stage.id} className={`animate-fade-in stagger-${si + 1}`}>
            {/* Stage Header */}
            <div className="glow-card rounded-lg p-4 mb-3" style={{ borderColor: colors.border }}>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="h-8 w-8 rounded-md flex items-center justify-center text-xs font-bold"
                    style={{ backgroundColor: colors.bg, color: colors.primary }}>
                    {si + 1}
                  </div>
                  <div>
                    <h2 className="text-sm font-bold" style={{ color: 'hsl(var(--foreground))' }}>{stage.name}</h2>
                    <span className="text-[10px] uppercase tracking-wider"
                      style={{ color: colors.primary }}>{stage.level}</span>
                  </div>
                </div>
                <span className="text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>
                  {completedInStage}/{stage.knowledge_points.length}
                </span>
              </div>
            </div>

            {/* Knowledge Points */}
            <div className="space-y-2 ml-4 border-l-2 pl-4" style={{ borderColor: colors.border }}>
              {stage.knowledge_points.map(point => {
                const isExpanded = expandedPoints.has(point.id)
                return (
                  <div key={point.id} className="glow-card rounded-lg overflow-hidden">
                    {/* Point Header */}
                    <button
                      className="w-full flex items-center gap-3 p-3 text-left transition-colors"
                      onClick={() => togglePoint(point.id)}
                    >
                      <StatusIcon status={point.status} />
                      {isExpanded ? <ChevronDown className="h-3.5 w-3.5 shrink-0" style={{ color: 'hsl(var(--muted-foreground))' }} /> : <ChevronRight className="h-3.5 w-3.5 shrink-0" style={{ color: 'hsl(var(--muted-foreground))' }} />}
                      <span className="text-sm flex-1" style={{ color: 'hsl(var(--foreground))' }}>
                        {point.title}
                      </span>
                      <span className="text-[10px] font-mono" style={{ color: 'hsl(var(--muted-foreground))' }}>
                        {'*'.repeat(point.difficulty)}{'*'.repeat(0)}
                      </span>
                    </button>

                    {/* Expanded Content */}
                    {isExpanded && (
                      <div className="px-4 pb-4 space-y-3 border-t" style={{ borderColor: 'rgba(255,255,255,0.05)' }}>
                        {/* Principle */}
                        <div className="pt-3">
                          <h4 className="text-[10px] uppercase tracking-wider font-semibold mb-1.5"
                            style={{ color: 'var(--neon-blue)' }}>Principle</h4>
                          <p className="text-xs leading-relaxed" style={{ color: 'hsl(var(--muted-foreground))' }}>
                            {point.principle}
                          </p>
                        </div>

                        {/* Resources */}
                        {point.resources.length > 0 && (
                          <div>
                            <h4 className="text-[10px] uppercase tracking-wider font-semibold mb-1.5"
                              style={{ color: 'var(--neon-blue)' }}>Resources</h4>
                            <div className="space-y-1">
                              {point.resources.map((r, ri) => (
                                <div key={ri} className="flex items-center gap-2 text-xs">
                                  <BookOpen className="h-3 w-3 shrink-0" style={{ color: 'hsl(var(--muted-foreground))' }} />
                                  {r.url ? (
                                    <a href={r.url} target="_blank" rel="noopener noreferrer"
                                      className="flex items-center gap-1 hover:underline"
                                      style={{ color: 'var(--neon-blue)' }}>
                                      {r.title} <ExternalLink className="h-2.5 w-2.5" />
                                    </a>
                                  ) : (
                                    <span style={{ color: 'hsl(var(--foreground))' }}>{r.title}{r.chapter ? ` - ${r.chapter}` : ''}</span>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}

                        {/* Tools */}
                        {point.tools.length > 0 && (
                          <div>
                            <h4 className="text-[10px] uppercase tracking-wider font-semibold mb-1.5"
                              style={{ color: 'var(--neon-blue)' }}>Tools</h4>
                            <div className="flex flex-wrap gap-1.5">
                              {point.tools.map(tool => (
                                <span key={tool} className="text-[10px] px-2 py-0.5 rounded border"
                                  style={{ color: 'var(--neon-green)', borderColor: 'rgba(0, 255, 65, 0.2)', backgroundColor: 'rgba(0, 255, 65, 0.05)' }}>
                                  {tool}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {/* Info Row */}
                        <div className="flex items-center gap-4 text-xs" style={{ color: 'hsl(var(--muted-foreground))' }}>
                          <span className="flex items-center gap-1">
                            <Clock className="h-3 w-3" /> {point.estimated_hours}h estimated
                          </span>
                          <span>Difficulty: {'*'.repeat(point.difficulty)}</span>
                        </div>

                        {/* Action Buttons */}
                        <div className="flex gap-2 pt-1">
                          {point.status !== 'completed' && (
                            <>
                              {point.status === 'not_started' && (
                                <button onClick={() => handleProgress(point, 'in_progress')}
                                  className="text-xs px-3 py-1.5 rounded-md border transition-colors"
                                  style={{ color: 'var(--neon-amber)', borderColor: 'rgba(255, 176, 0, 0.3)', backgroundColor: 'rgba(255, 176, 0, 0.05)' }}>
                                  Start Learning
                                </button>
                              )}
                              <button onClick={() => handleProgress(point, 'completed')}
                                className="text-xs px-3 py-1.5 rounded-md border transition-colors"
                                style={{ color: 'var(--neon-green)', borderColor: 'rgba(0, 255, 65, 0.3)', backgroundColor: 'rgba(0, 255, 65, 0.05)' }}>
                                Mark Complete
                              </button>
                            </>
                          )}
                          {point.status === 'completed' && (
                            <span className="text-xs flex items-center gap-1" style={{ color: 'var(--neon-green)' }}>
                              <CheckCircle2 className="h-3.5 w-3.5" /> Completed
                            </span>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          </div>
        )
      })}
    </div>
  )
}

function StatusIcon({ status }: { status: string }) {
  switch (status) {
    case 'completed':
      return <CheckCircle2 className="h-4 w-4 shrink-0" style={{ color: 'var(--neon-green)' }} />
    case 'in_progress':
      return <Clock className="h-4 w-4 shrink-0" style={{ color: 'var(--neon-amber)' }} />
    default:
      return <Circle className="h-4 w-4 shrink-0" style={{ color: 'hsl(var(--muted-foreground))' }} />
  }
}
