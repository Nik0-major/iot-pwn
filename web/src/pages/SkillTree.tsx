import { useEffect, useState } from 'react'
import { fetchSkillTree, type SkillNode } from '@/api/client'

export function SkillTree() {
  const [nodes, setNodes] = useState<SkillNode[]>([])
  const [loading, setLoading] = useState(true)
  const [activeDomain, setActiveDomain] = useState<string>('all')

  useEffect(() => {
    fetchSkillTree().then(setNodes).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="animate-pulse"><div className="glow-card rounded-lg h-96" /></div>

  const iotNodes = nodes.filter(n => n.domain === 'iot')
  const pwnNodes = nodes.filter(n => n.domain === 'pwn')
  const displayNodes = activeDomain === 'iot' ? iotNodes : activeDomain === 'pwn' ? pwnNodes : nodes

  const statusColors: Record<string, { bg: string; border: string; text: string; glow: string }> = {
    completed: { bg: 'rgba(0, 255, 65, 0.1)', border: 'rgba(0, 255, 65, 0.4)', text: 'var(--neon-green)', glow: '0 0 15px rgba(0, 255, 65, 0.3)' },
    in_progress: { bg: 'rgba(255, 176, 0, 0.1)', border: 'rgba(255, 176, 0, 0.4)', text: 'var(--neon-amber)', glow: '0 0 15px rgba(255, 176, 0, 0.3)' },
    not_started: { bg: 'rgba(255, 255, 255, 0.02)', border: 'rgba(255, 255, 255, 0.1)', text: 'hsl(var(--muted-foreground))', glow: 'none' },
  }

  const stageLabels: Record<string, string> = { beginner: 'Beginner', intermediate: 'Intermediate', advanced: 'Advanced' }

  // Group by domain and stage
  const grouped: Record<string, Record<string, SkillNode[]>> = {}
  for (const node of displayNodes) {
    if (!grouped[node.domain]) grouped[node.domain] = {}
    if (!grouped[node.domain][node.stage]) grouped[node.domain][node.stage] = []
    grouped[node.domain][node.stage].push(node)
  }

  const domainLabels: Record<string, { label: string; color: string }> = {
    iot: { label: 'IoT Security', color: 'var(--neon-blue)' },
    pwn: { label: 'PWN / Binary Exploitation', color: 'var(--neon-red)' },
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Filters */}
      <div className="flex items-center gap-3">
        {['all', 'iot', 'pwn'].map(d => (
          <button key={d} onClick={() => setActiveDomain(d)}
            className="text-xs px-3 py-1.5 rounded-md border transition-all"
            style={{
              color: activeDomain === d ? 'var(--neon-blue)' : 'hsl(var(--muted-foreground))',
              borderColor: activeDomain === d ? 'rgba(0, 212, 255, 0.3)' : 'rgba(255,255,255,0.1)',
              backgroundColor: activeDomain === d ? 'rgba(0, 212, 255, 0.05)' : 'transparent',
            }}>
            {d === 'all' ? 'All' : d.toUpperCase()}
          </button>
        ))}
        <div className="ml-auto flex items-center gap-4 text-xs">
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: 'var(--neon-green)', boxShadow: '0 0 6px rgba(0, 255, 65, 0.5)' }} />
            Completed
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: 'var(--neon-amber)', boxShadow: '0 0 6px rgba(255, 176, 0, 0.5)' }} />
            In Progress
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.2)' }} />
            Not Started
          </span>
        </div>
      </div>

      {/* Skill Tree Visualization */}
      {Object.entries(grouped).map(([domain, stages]) => (
        <div key={domain} className="space-y-4">
          <h2 className="text-sm font-bold tracking-wider" style={{ color: domainLabels[domain]?.color }}>
            {domainLabels[domain]?.label || domain}
          </h2>

          {['beginner', 'intermediate', 'advanced'].map(stage => {
            const stageNodes = stages[stage]
            if (!stageNodes) return null
            const stageColors: Record<string, string> = {
              beginner: 'rgba(0, 255, 65, 0.15)',
              intermediate: 'rgba(255, 176, 0, 0.15)',
              advanced: 'rgba(255, 0, 64, 0.15)',
            }

            return (
              <div key={stage}>
                <div className="flex items-center gap-2 mb-2">
                  <div className="h-px flex-1" style={{ backgroundColor: stageColors[stage] }} />
                  <span className="text-[10px] uppercase tracking-widest px-2"
                    style={{ color: 'hsl(var(--muted-foreground))' }}>
                    {stageLabels[stage]}
                  </span>
                  <div className="h-px flex-1" style={{ backgroundColor: stageColors[stage] }} />
                </div>

                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
                  {stageNodes.map(node => {
                    const sc = statusColors[node.status] || statusColors.not_started
                    return (
                      <div key={node.id}
                        className="rounded-lg p-3 border text-center transition-all cursor-default hover:scale-105"
                        style={{
                          backgroundColor: sc.bg,
                          borderColor: sc.border,
                          boxShadow: sc.glow,
                        }}>
                        <p className="text-xs font-medium leading-tight mb-1" style={{ color: sc.text }}>
                          {node.title}
                        </p>
                        <span className="text-[10px]" style={{ color: 'hsl(var(--muted-foreground))' }}>
                          {'*'.repeat(node.difficulty)}
                        </span>
                      </div>
                    )
                  })}
                </div>
              </div>
            )
          })}
        </div>
      ))}
    </div>
  )
}
