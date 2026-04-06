import { useEffect, useState } from 'react'
import { ExternalLink, Terminal, Copy, Check } from 'lucide-react'
import { fetchTools, type Tool } from '@/api/client'

export function Toolbox() {
  const [tools, setTools] = useState<Tool[]>([])
  const [loading, setLoading] = useState(true)
  const [copiedId, setCopiedId] = useState<number | null>(null)
  const [expandedId, setExpandedId] = useState<number | null>(null)

  useEffect(() => {
    fetchTools().then(setTools).finally(() => setLoading(false))
  }, [])

  const copyCmd = async (tool: Tool) => {
    await navigator.clipboard.writeText(tool.install_cmd.split('\n')[0])
    setCopiedId(tool.id)
    setTimeout(() => setCopiedId(null), 2000)
  }

  if (loading) return <div className="animate-pulse space-y-4">{[1,2,3].map(i => <div key={i} className="glow-card rounded-lg h-32" />)}</div>

  // Group by category
  const grouped: Record<string, Tool[]> = {}
  for (const tool of tools) {
    if (!grouped[tool.category]) grouped[tool.category] = []
    grouped[tool.category].push(tool)
  }

  const catLabels: Record<string, string> = {
    debugger: 'Debuggers', exploit_framework: 'Exploit Frameworks',
    firmware_analysis: 'Firmware Analysis', reverse_engineering: 'Reverse Engineering',
    emulation: 'Emulation', network_analysis: 'Network Analysis',
    exploit_tool: 'Exploit Tools', analysis: 'Analysis Tools',
  }

  return (
    <div className="max-w-5xl space-y-8 animate-fade-in">
      <p className="text-sm" style={{ color: 'hsl(var(--muted-foreground))' }}>
        Essential security tools for IoT hacking and binary exploitation. Click to expand details.
      </p>

      {Object.entries(grouped).map(([category, catTools]) => (
        <div key={category}>
          <h2 className="text-xs font-semibold tracking-widest uppercase mb-3"
            style={{ color: 'var(--neon-blue)' }}>
            {catLabels[category] || category}
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {catTools.map((tool, i) => (
              <div key={tool.id}
                className={`glow-card rounded-lg overflow-hidden animate-fade-in stagger-${(i % 6) + 1}`}>
                {/* Header */}
                <button
                  className="w-full p-4 text-left flex items-center gap-3"
                  onClick={() => setExpandedId(expandedId === tool.id ? null : tool.id)}
                >
                  <Terminal className="h-5 w-5 shrink-0" style={{ color: 'var(--neon-green)' }} />
                  <div className="flex-1">
                    <h3 className="text-sm font-bold" style={{ color: 'hsl(var(--foreground))' }}>
                      {tool.name}
                    </h3>
                    <p className="text-xs mt-0.5" style={{ color: 'hsl(var(--muted-foreground))' }}>
                      {tool.description.slice(0, 80)}{tool.description.length > 80 ? '...' : ''}
                    </p>
                  </div>
                </button>

                {/* Expanded */}
                {expandedId === tool.id && (
                  <div className="px-4 pb-4 space-y-3 border-t" style={{ borderColor: 'rgba(255,255,255,0.05)' }}>
                    <p className="text-xs pt-3" style={{ color: 'hsl(var(--muted-foreground))' }}>
                      {tool.description}
                    </p>

                    {/* Install Command */}
                    <div>
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-[10px] uppercase tracking-wider" style={{ color: 'var(--neon-blue)' }}>Install</span>
                        <button onClick={() => copyCmd(tool)} className="text-xs flex items-center gap-1 transition-colors"
                          style={{ color: copiedId === tool.id ? 'var(--neon-green)' : 'hsl(var(--muted-foreground))' }}>
                          {copiedId === tool.id ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3" />}
                          {copiedId === tool.id ? 'Copied' : 'Copy'}
                        </button>
                      </div>
                      <pre className="text-xs p-2 rounded-md overflow-x-auto"
                        style={{ backgroundColor: 'rgba(0,0,0,0.3)', color: 'var(--neon-green)' }}>
                        {tool.install_cmd}
                      </pre>
                    </div>

                    {/* Usage */}
                    <div>
                      <span className="text-[10px] uppercase tracking-wider block mb-1"
                        style={{ color: 'var(--neon-blue)' }}>Usage Example</span>
                      <pre className="text-xs p-2 rounded-md overflow-x-auto"
                        style={{ backgroundColor: 'rgba(0,0,0,0.3)', color: 'hsl(var(--foreground))' }}>
                        {tool.usage_example}
                      </pre>
                    </div>

                    {/* Related Points */}
                    {tool.related_points.length > 0 && (
                      <div className="flex flex-wrap gap-1.5">
                        {tool.related_points.map(rp => (
                          <span key={rp} className="text-[10px] px-2 py-0.5 rounded border"
                            style={{ color: 'hsl(var(--muted-foreground))', borderColor: 'rgba(255,255,255,0.1)' }}>
                            {rp}
                          </span>
                        ))}
                      </div>
                    )}

                    {/* Doc Link */}
                    {tool.documentation_url && (
                      <a href={tool.documentation_url} target="_blank" rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-xs transition-colors"
                        style={{ color: 'var(--neon-blue)' }}>
                        Documentation <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
